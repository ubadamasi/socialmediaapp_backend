"""
The AI analysis service: what it sends (prompt bytes, schema, model; never an author or Sentinel id), what it records
about the model that answered, and how it reads the answers.
"""
import json
from pathlib import Path
from types import SimpleNamespace

from django.test import SimpleTestCase, override_settings

from integrations.ai.analysis import AIAnalysisService
from integrations.ai.prompts import NARRATIVE_PROMPT, SENTIMENT_PROMPT
from integrations.ai.schemas import DISCOVERY_RESPONSE_SCHEMA, NARRATIVE_RESPONSE_SCHEMA, SENTIMENT_RESPONSE_SCHEMA
from integrations.base.ai import model_info
from integrations.exceptions import APIResponseError, IntegrationError, ServiceConfigurationError, \
    ServiceUnavailableError
from integrations.testing import contract_example, error_response, fake_social_api, sent_json

NO_PINS = dict(SENTINEL_AI_MODEL="", SENTINEL_AI_DISCOVERY_MODEL="", SENTINEL_AI_SENTIMENT_MODEL="",
               SENTINEL_AI_NARRATIVE_MODEL="")
SCHEMAS = Path(__file__).resolve().parent / "schemas"


def generated(output, alias="bsa-ai-1", build="3f9a1c2b7d4e", task="sentiment"):
    return {"task": task, "output": output, "model": {"alias": alias, "build": build},
            "usage": {"input_tokens": 1, "output_tokens": 1, "upstream_ms": 1, "attempts": 1},
            "schema_adjustments": []}


def sentiment(number, **extra):
    return {"post_number": number, "sentiment": "negative", "confidence": 0.8, "summary": "s", "aspects": [],
            "emotions": {"anger": 0.7, "joy": 0.0, "sadness": 0.3, "surprise": 0.0},
            "flags": {"hate_speech": 0.0, "harassment": 0.0, "incitement": 0.1}, **extra}


class Fake:
    def __init__(self, *answers):
        self.answers, self.requests = list(answers), []

    def __call__(self, request):
        self.requests.append(request)
        answer = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        return answer(request) if callable(answer) else answer

    def service(self, model=None):
        return AIAnalysisService(fake_social_api(self), model=model)

    def bodies(self):
        return [sent_json(r) for r in self.requests]


@override_settings(**NO_PINS)
class RequestTests(SimpleTestCase):
    def test_sentiment_requests_carry_no_author_or_post_id(self):
        fake = Fake(generated([sentiment(1), sentiment(2)]))
        posts = [
            {"content": "@private_person_99 on 𝕏\n\nFuel is scarce", "platform": "twitter",
             "author_username": "private_person_99", "author": "private_person_99", "_post_id": "post-uuid-123"},
            {"content": "other_person on Instagram\n\nQueues again", "platform": "instagram",
             "author": "other_person", "_post_id": "post-uuid-456"},
        ]
        results = fake.service().analyze_sentiment(posts)
        [request] = fake.requests
        raw = request.content.decode("utf-8")
        for private in ("private_person_99", "other_person", "post-uuid-123", "post-uuid-456", "author"):
            self.assertNotIn(private, raw)
        body = sent_json(request)
        self.assertEqual(set(body), {"task", "prompt", "response_schema"})  # no model key without a setting
        self.assertEqual(body["task"], "sentiment")
        self.assertEqual(body["response_schema"], SENTIMENT_RESPONSE_SCHEMA)
        self.assertEqual(body["prompt"], SENTIMENT_PROMPT.format(
            posts="Post 1 (on twitter):\nFuel is scarce\n\nPost 2 (on instagram):\nQueues again\n"))
        self.assertEqual([r.post_index for r in results], [0, 1])

    def test_the_attribution_line_is_dropped_only_in_its_own_shape(self):
        fmt = AIAnalysisService(fake_social_api(lambda r: {}))._format_posts
        kept = [
            "Shame on Instagram\nthey deleted my post",  # text right on the next line: the post's own words
            "Peace on X\n\nfor everyone",  # no "@" and not Instagram
            "@SomeAgency on Monday\n\nannounced new fuel prices",  # "on" a word that is not a platform
            "@SomeAgency on Xmas eve\n\nannounced",
            "Fuel is scarce",
        ]
        for content in kept:
            self.assertEqual(fmt([{"content": content, "platform": "twitter"}]),
                             f"Post 1 (on twitter):\n{content}\n")
        dropped = {
            "@EkoNews_X on 𝕏\n\nJUST IN: news": "JUST IN: news",
            "@someone on Twitter": "",
            "@a.b on X\r\n\r\nline one\nline two": "line one\nline two",
            "kitchen_recipes on Instagram\n\n\nRecipe": "Recipe",
        }
        for content, text in dropped.items():
            self.assertEqual(fmt([{"content": content, "platform": "twitter"}]), f"Post 1 (on twitter):\n{text}\n")
        self.assertEqual(fmt([{"content": None, "platform": "twitter"}]), "Post 1 (on twitter):\n\n")

    def test_narrative_request(self):
        fake = Fake(generated({"dominant_narratives": ["n"], "themes": [], "entities": [], "summary": "s"},
                              task="narrative"))
        items = [{"type": "news", "title": "T", "content": "News text"},
                 {"type": "social", "platform": "twitter", "content": "@x on X\n\nPost text", "author": "x"}]
        result = fake.service().analyze_narrative(items)
        body = sent_json(fake.requests[0])
        self.assertEqual(body["task"], "narrative")
        self.assertEqual(body["response_schema"], NARRATIVE_RESPONSE_SCHEMA)
        self.assertEqual(body["prompt"], NARRATIVE_PROMPT.format(
            posts="Post 1 (on unknown):\nNews text\n\nPost 2 (on twitter):\nPost text\n",
            context="No additional context provided."))
        self.assertEqual(result.dominant_narratives, ["n"])

    def test_discovery_request_and_clean_up(self):
        fake = Fake(generated({
            "keywords": ["fuel price; Lagos queues", "fuel price", "x " * 20],
            "hashtags": ["#FuelPrice #LagosQueues", "#FuelPriceHike荣耀", "#Three", "#Four"],
            "topics": [{"name": "Fuel", "relevance_score": 0.9}], "keyword_scores": [{"keyword": "fuel price"}],
        }, task="discovery"))
        articles = [{"title": "Queues return", "content": None, "description": "Motorists waited."},
                    {"title": None, "content": "Prices rose."}]
        result = fake.service().discover_signals(articles, max_keywords=5, max_hashtags=3)
        body = sent_json(fake.requests[0])
        self.assertEqual(body["task"], "discovery")
        self.assertEqual(body["response_schema"], DISCOVERY_RESPONSE_SCHEMA)
        self.assertIn("Article 1:\nTitle: Queues return\nContent: Motorists waited.\n", body["prompt"])
        self.assertIn("Article 2:\nTitle: \nContent: Prices rose.\n", body["prompt"])
        self.assertEqual(result.keywords, ["fuel price", "Lagos queues"])
        self.assertEqual(result.hashtags, ["#FuelPrice", "#LagosQueues", "#Three"])
        self.assertEqual(result.topics[0].related_keywords, [])
        self.assertEqual(result.confidence_scores, {"fuel price": 0.5})


@override_settings(**NO_PINS)
class ProvenanceTests(SimpleTestCase):
    def test_records_the_model_the_service_reported(self):
        fake = Fake(generated([sentiment(1)]))
        service = fake.service()
        service.analyze_sentiment([{"content": "a", "platform": "twitter"}])
        self.assertEqual(model_info(service, "sentiment"),
                         {"service": "beesoft-social-api", "task": "sentiment", "model": "bsa-ai-1",
                          "build": "3f9a1c2b7d4e"})
        self.assertEqual(model_info(service, "narrative"),
                         {"service": "beesoft-social-api", "task": "narrative", "model": None, "build": None})

    def test_several_models_in_one_step_are_all_recorded(self):
        fake = Fake(generated([sentiment(n) for n in range(1, 11)], build="aaaaaaaaaaaa"),
                    generated([sentiment(1)], alias="bsa-ai-2", build="bbbbbbbbbbbb"))
        service = fake.service()
        service.analyze_sentiment([{"content": str(n), "platform": "twitter"} for n in range(11)])
        info = model_info(service, "sentiment")
        self.assertEqual((info["model"], info["build"]), ("bsa-ai-2", "bbbbbbbbbbbb"))
        self.assertEqual(info["models"], [{"model": "bsa-ai-1", "build": "aaaaaaaaaaaa"},
                                          {"model": "bsa-ai-2", "build": "bbbbbbbbbbbb"}])
        self.assertEqual(service.served_models("sentiment"), info["models"])
        self.assertEqual(service.served_models("discovery"), [])

    def test_objects_without_provenance(self):
        self.assertEqual(model_info(SimpleNamespace(), "narrative"),
                         {"service": "SimpleNamespace", "task": "narrative", "model": None, "build": None})

    def test_the_contract_example_answer(self):
        example = contract_example("ai-generate.response.json")
        service = Fake(example).service()
        results = service.analyze_sentiment([{"content": "a", "platform": "twitter"},
                                             {"content": "b", "platform": "twitter"}])
        self.assertEqual([(r.post_index, r.sentiment, r.confidence) for r in results],
                         [(0, "negative", 0.86), (1, "negative", 0.91)])
        self.assertEqual((model_info(service, "sentiment")["model"], model_info(service, "sentiment")["build"]),
                         (example["model"]["alias"], example["model"]["build"]))

    def test_an_answer_without_a_model_is_refused(self):
        for identity in (None, {}, {"alias": ""}, {"alias": "has spaces"}):
            with self.subTest(identity):
                answer = generated([sentiment(1)])
                answer["model"] = identity
                with self.assertRaises(APIResponseError):
                    Fake(answer).service().analyze_sentiment([{"content": "a", "platform": "twitter"}])


class ModelChoiceTests(SimpleTestCase):
    def tasks(self, service, fake):
        service.discover_signals([{"title": "t", "content": "c"}])
        service.analyze_sentiment([{"content": "a", "platform": "twitter"}])
        service.analyze_narrative([{"content": "a", "platform": "twitter"}])
        return {body["task"]: body.get("model") for body in fake.bodies()}

    def fake(self):
        return Fake(lambda request: generated({} if sent_json(request)["task"] != "sentiment" else [sentiment(1)]))

    @override_settings(**NO_PINS)
    def test_no_setting_sends_no_model(self):
        fake = self.fake()
        self.assertEqual(self.tasks(fake.service(), fake), {"discovery": None, "sentiment": None, "narrative": None})

    @override_settings(**{**NO_PINS, "SENTINEL_AI_MODEL": "bsa-ai-1", "SENTINEL_AI_SENTIMENT_MODEL": "bsa-ai-2"})
    def test_task_setting_then_general_setting(self):
        fake = self.fake()
        self.assertEqual(self.tasks(fake.service(), fake),
                         {"discovery": "bsa-ai-1", "sentiment": "bsa-ai-2", "narrative": "bsa-ai-1"})

    @override_settings(**{**NO_PINS, "SENTINEL_AI_MODEL": "bsa-ai-1", "SENTINEL_AI_SENTIMENT_MODEL": "bsa-ai-2"})
    def test_requested_model_reaches_every_task(self):
        fake = self.fake()
        self.assertEqual(self.tasks(fake.service(model="bsa-ai-3"), fake),
                         {"discovery": "bsa-ai-3", "sentiment": "bsa-ai-3", "narrative": "bsa-ai-3"})

    @override_settings(**{**NO_PINS, "SENTINEL_AI_NARRATIVE_MODEL": "Not An Alias"})
    def test_a_bad_alias_is_refused_before_any_request(self):
        fake = self.fake()
        with self.assertRaises(ServiceConfigurationError) as caught:
            fake.service().analyze_narrative([{"content": "a", "platform": "twitter"}])
        self.assertIn("SENTINEL_AI_NARRATIVE_MODEL", str(caught.exception))
        self.assertEqual(fake.requests, [])
        with self.assertRaises(ServiceConfigurationError):
            AIAnalysisService(fake_social_api(fake), model="UPPER")


@override_settings(**NO_PINS)
class AnswerTests(SimpleTestCase):
    def test_emotions_and_flags_are_coerced_with_defaults(self):
        answer = sentiment(1, emotions={"anger": "0.5"}, flags=None, aspects=[{"aspect": "price"}])
        [result] = Fake(generated([answer])).service().analyze_sentiment([{"content": "a", "platform": "twitter"}])
        self.assertEqual(result.emotions, {"anger": 0.5, "joy": 0.0, "sadness": 0.0, "surprise": 0.0})
        self.assertEqual(result.flags, {"hate_speech": 0.0, "harassment": 0.0, "incitement": 0.0})
        self.assertEqual(result.aspects[0].to_dict(), {"aspect": "price", "sentiment": "neutral", "confidence": 0.5})
        [plain] = Fake(generated([sentiment(1)])).service().analyze_sentiment(
            [{"content": "a", "platform": "twitter"}], include_aspects=False)
        self.assertEqual(plain.aspects, [])

    def test_narrative_defaults(self):
        answer = generated({"themes": [{"theme": "t"}], "entities": [{"name": "INEC"}]}, task="narrative")
        result = Fake(answer).service().analyze_narrative([{"content": "a", "platform": "twitter"}], context="c")
        self.assertEqual(result.dominant_narratives, [])
        self.assertEqual(result.themes[0].to_dict(), {"theme": "t", "prevalence": 0.5, "supporting_evidence": []})
        self.assertEqual(result.entities[0].to_dict(),
                         {"name": "INEC", "type": "unknown", "mentions": 1, "sentiment": None})
        self.assertEqual(result.summary, "")

    def test_an_unreadable_answer_is_reported_without_its_text(self):
        answer = generated([sentiment(1, emotions={"anger": "very angry at someone"})])
        with self.assertRaises(IntegrationError) as caught:
            Fake(answer).service().analyze_sentiment([{"content": "a", "platform": "twitter"}])
        self.assertNotIn("very angry", str(caught.exception))
        self.assertIn("could not be read", str(caught.exception))
        with self.assertRaises(APIResponseError):
            Fake(generated(["not", "an object"], task="discovery")).service().discover_signals([{"title": "t"}])

    def test_a_failed_batch_fails_the_call(self):
        fake = Fake(generated([sentiment(n) for n in range(1, 11)]),
                    lambda request: error_response("upstream_unavailable", 503, request, reason="unreachable",
                                                   retry_after=30))
        with self.assertRaises(ServiceUnavailableError):
            fake.service().analyze_sentiment([{"content": str(n), "platform": "twitter"} for n in range(15)])
        self.assertEqual(len(fake.requests), 2)

    def test_a_batch_refused_for_a_moment_is_sent_again(self):
        # Every AI slot taken (busy) or this client over its rate (client_quota): the batch is retried after the
        # service's Retry-After, and the batches already answered are kept.
        for code, status, reason in (("upstream_unavailable", 503, "busy"), ("rate_limited", 429, "client_quota")):
            with self.subTest(reason):
                fake = Fake(generated([sentiment(n) for n in range(1, 11)]),
                            lambda request, c=code, s=status, r=reason: error_response(c, s, request, reason=r,
                                                                                       retry_after=6),
                            generated([sentiment(n) for n in range(1, 11)]),
                            generated([sentiment(n) for n in range(1, 11)]))
                results = fake.service().analyze_sentiment([{"content": str(n), "platform": "twitter"}
                                                            for n in range(30)])
                self.assertEqual(len(results), 30)
                self.assertEqual(len(fake.requests), 4)
                self.assertEqual(fake.bodies()[1], fake.bodies()[2])  # the refused batch, sent again unchanged


class SchemaTests(SimpleTestCase):
    def test_response_schemas_match_the_snapshots(self):
        """The schemas the service was checked against (its wire fixtures); a change here needs a new evaluation."""
        for name, schema in (("discovery", DISCOVERY_RESPONSE_SCHEMA), ("sentiment", SENTIMENT_RESPONSE_SCHEMA),
                             ("narrative", NARRATIVE_RESPONSE_SCHEMA)):
            with self.subTest(name):
                snapshot = (SCHEMAS / f"{name}.json").read_text(encoding="utf-8")
                self.assertEqual(json.dumps(schema), json.dumps(json.loads(snapshot)))

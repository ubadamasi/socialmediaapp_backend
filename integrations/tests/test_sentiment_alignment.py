"""
Sentiment results are paired with posts by post number, never by list position: a model that skips, merges or
reorders posts must not attach one author's sentiment or content flags to another author's post.
"""
import re
from unittest import mock

from django.test import SimpleTestCase, override_settings

from flows.tasks import sentiment_analysis
from integrations.ai.analysis import AIAnalysisService
from integrations.base.ai import SentimentResult
from integrations.testing import fake_social_api, sent_json


def answer(number, sentiment="neutral", **flags):
    data = {
        "sentiment": sentiment, "confidence": 0.9, "summary": f"post {number}", "aspects": [],
        "emotions": {"anger": 0.25, "joy": 0.25, "sadness": 0.25, "surprise": 0.25},
        "flags": {"hate_speech": 0.0, "harassment": 0.0, "incitement": 0.0, **flags},
    }
    if number is not None:
        data["post_number"] = number
    return data


def generated(output, alias="bsa-ai-1", build="3f9a1c2b7d4e", task="sentiment"):
    """An /v1/ai/generate answer, in the contract's shape."""
    return {"task": task, "output": output, "model": {"alias": alias, "build": build},
            "usage": {"input_tokens": 10, "output_tokens": 10, "upstream_ms": 5, "attempts": 1},
            "schema_adjustments": []}


class MatchToPostsTests(SimpleTestCase):
    match = staticmethod(AIAnalysisService._match_to_posts)

    def test_reordered_answers_go_back_to_their_posts(self):
        matched = self.match([answer(3), answer(1), answer(2)], 3)
        self.assertEqual([position for position, _ in matched], [0, 1, 2])
        self.assertEqual([a["summary"] for _, a in matched], ["post 1", "post 2", "post 3"])

    def test_a_skipped_post_gets_no_result_and_shifts_nothing(self):
        matched = self.match([answer(1), answer(3)], 3)
        self.assertEqual([(p, a["summary"]) for p, a in matched], [(0, "post 1"), (2, "post 3")])

    def test_repeated_out_of_range_and_bad_numbers_are_dropped(self):
        matched = self.match([answer(1), answer(1, "negative"), answer(4), answer(0), {"post_number": "2"}, "x"], 3)
        self.assertEqual([(p, a["sentiment"]) for p, a in matched], [(0, "neutral")])

    def test_unnumbered_answers_are_positional_only_when_one_per_post(self):
        self.assertEqual([p for p, _ in self.match([answer(None), answer(None)], 2)], [0, 1])
        self.assertEqual(self.match([answer(None)], 2), [])
        self.assertEqual(self.match({"not": "a list"}, 2), [])


class AnalyzeSentimentTests(SimpleTestCase):
    def test_post_index_spans_batches(self):
        replies = iter([
            # Batch 1 (posts 0-9): post 5 skipped, the rest out of order
            [answer(n) for n in (10, 9, 8, 7, 6, 4, 3, 2, 1)],
            # Batch 2 (posts 10-11)
            [answer(2, "negative"), answer(1, "positive")],
        ])
        requests = []

        def handler(request):
            requests.append(request)
            return generated(next(replies))

        service = AIAnalysisService(fake_social_api(handler))
        posts = [{"content": f"post {n}", "platform": "twitter", "author_username": f"user{n}"} for n in range(12)]
        results = service.analyze_sentiment(posts)
        self.assertEqual([r.post_index for r in results], [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11])
        self.assertEqual([(r.post_index, r.sentiment) for r in results[-2:]], [(10, "positive"), (11, "negative")])
        self.assertEqual(len(requests), 2)
        posts_per_request = [len(re.findall(r"^Post \d+ \(on twitter\):$", sent_json(r)["prompt"], re.M))
                             for r in requests]
        self.assertEqual(posts_per_request, [10, 2])


class SentimentStepPairingTests(SimpleTestCase):
    def test_flags_reach_the_post_the_result_is_for(self):
        posts = [{"content": f"post {n}", "_post_id": f"id-{n}"} for n in range(3)]
        flagged = SentimentResult(sentiment="negative", confidence=0.9, summary="", post_index=2,
                                  flags={"hate_speech": 0.0, "harassment": 0.0, "incitement": 0.95})
        plain = SentimentResult(sentiment="neutral", confidence=0.9, summary="", post_index=0)
        provider = mock.Mock()
        # Post 1 skipped by the model: the flagged result is for post 2, though it is second in the list
        provider.analyze_sentiment.return_value = [plain, flagged]
        with mock.patch.object(sentiment_analysis, "_route_ai_flags") as route:
            sentiment_analysis._analyze_posts_sentiment(provider, posts)
        routed = {c.kwargs["post_id"]: c.kwargs["flags"] for c in route.call_args_list}
        self.assertEqual(routed["id-2"]["incitement"], 0.95)
        self.assertNotIn("incitement", routed.get("id-1", {}))


class ModelSelectionTests(SimpleTestCase):
    """Model choice, first match wins: the service's model (evaluate_ai --model), SENTINEL_AI_<TASK>_MODEL,
    SENTINEL_AI_MODEL; with none, no model is sent and the service uses its default for the task."""

    def service(self, model=None):
        return AIAnalysisService(fake_social_api(lambda request: generated({})), model=model)

    @override_settings(SENTINEL_AI_MODEL="", SENTINEL_AI_DISCOVERY_MODEL="", SENTINEL_AI_SENTIMENT_MODEL="",
                       SENTINEL_AI_NARRATIVE_MODEL="")
    def test_no_setting_sends_no_model(self):
        self.assertEqual([self.service().model_for(t) for t in ("discovery", "sentiment", "narrative")],
                         [None, None, None])

    @override_settings(SENTINEL_AI_MODEL="bsa-ai-1", SENTINEL_AI_SENTIMENT_MODEL="bsa-ai-2",
                       SENTINEL_AI_DISCOVERY_MODEL="", SENTINEL_AI_NARRATIVE_MODEL="")
    def test_per_task_models_override_the_default(self):
        service = self.service()
        self.assertEqual(service.model_for("sentiment"), "bsa-ai-2")
        self.assertEqual(service.model_for("discovery"), "bsa-ai-1")
        self.assertEqual(service.model_for("narrative"), "bsa-ai-1")

    @override_settings(SENTINEL_AI_MODEL="bsa-ai-1", SENTINEL_AI_SENTIMENT_MODEL="bsa-ai-2")
    def test_requested_model_overrides_every_setting(self):
        service = self.service(model="bsa-ai-3")
        self.assertEqual([service.model_for(t) for t in ("discovery", "sentiment", "narrative")], ["bsa-ai-3"] * 3)

    def test_hashtags_in_other_scripts_are_dropped(self):
        terms = AIAnalysisService._one_term_per_entry(["#FuelPriceHike荣耀", "#KogiFloods", "#Ọ̀yọ́Rising"],
                                                      hashtags=True)
        self.assertEqual(terms, ["#KogiFloods", "#Ọ̀yọ́Rising"])

    def test_hashtag_pattern(self):
        usable = AIAnalysisService._HASHTAG_RE.fullmatch
        self.assertTrue(usable("#FuelPriceHike"))
        self.assertTrue(usable("ASUUStrike2026"))
        self.assertFalse(usable("#a"))
        self.assertFalse(usable("#Fuel Price"))
        self.assertFalse(usable("#" + "x" * 41))

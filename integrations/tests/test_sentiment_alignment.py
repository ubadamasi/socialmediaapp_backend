"""
Sentiment results are paired with posts by post number, never by list position: a model that skips, merges or
reorders posts must not attach one author's sentiment or content flags to another author's post.
"""
import json
from types import SimpleNamespace
from unittest import mock

from django.test import SimpleTestCase

from integrations.ai.gemini import GeminiProvider
from integrations.base.ai import SentimentResult
from integrations.base.provider import ProviderConfig
from flows.tasks import sentiment_analysis


def answer(number, sentiment="neutral", **flags):
    data = {
        "sentiment": sentiment, "confidence": 0.9, "summary": f"post {number}", "aspects": [],
        "emotions": {"anger": 0.25, "joy": 0.25, "sadness": 0.25, "surprise": 0.25},
        "flags": {"hate_speech": 0.0, "harassment": 0.0, "incitement": 0.0, **flags},
    }
    if number is not None:
        data["post_number"] = number
    return data


class MatchToPostsTests(SimpleTestCase):
    match = staticmethod(GeminiProvider._match_to_posts)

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
        provider = GeminiProvider(ProviderConfig(api_key="test-key"))
        replies = iter([
            # Batch 1 (posts 0-9): post 5 skipped, the rest out of order
            json.dumps([answer(n) for n in (10, 9, 8, 7, 6, 4, 3, 2, 1)]),
            # Batch 2 (posts 10-11)
            json.dumps([answer(2, "negative"), answer(1, "positive")]),
        ])
        client = SimpleNamespace(models=SimpleNamespace(
            generate_content=lambda **kwargs: SimpleNamespace(text=next(replies))))
        posts = [{"content": f"post {n}", "platform": "twitter", "author_username": f"user{n}"} for n in range(12)]
        with mock.patch.object(provider, "_get_client", return_value=client):
            results = provider.analyze_sentiment(posts)
        self.assertEqual([r.post_index for r in results], [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11])
        self.assertEqual([(r.post_index, r.sentiment) for r in results[-2:]], [(10, "positive"), (11, "negative")])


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
    def test_per_task_models_override_the_default(self):
        provider = GeminiProvider(ProviderConfig(api_key="k", extra={
            "model": "", "models": {"sentiment": "gemini-3.6-flash", "discovery": "", "narrative": ""}}))
        self.assertEqual(provider.model_for("sentiment"), "gemini-3.6-flash")
        self.assertEqual(provider.model_for("discovery"), GeminiProvider.DEFAULT_MODEL_ID)
        self.assertEqual(GeminiProvider.DEFAULT_MODEL_ID, "gemini-3.5-flash-lite")

    def test_hashtags_in_other_scripts_are_dropped(self):
        terms = GeminiProvider._one_term_per_entry(["#FuelPriceHike荣耀", "#KogiFloods", "#Ọ̀yọ́Rising"], hashtags=True)
        self.assertEqual(terms, ["#KogiFloods", "#Ọ̀yọ́Rising"])

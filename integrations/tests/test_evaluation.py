"""The AI evaluation's metrics and runner, with a scripted provider (no model is called)."""
import json
import tempfile
from pathlib import Path
from unittest import mock

from django.core.management import call_command
from django.test import SimpleTestCase

from integrations.base.ai import SentimentResult, SignalDiscoveryResult
from integrations.evaluation import metrics, runner


class MetricsTests(SimpleTestCase):
    def test_classification_report(self):
        gold = ["positive", "positive", "negative", "neutral"]
        report = metrics.classification_report(gold, ["positive", "negative", "negative", None])
        self.assertEqual(report["accuracy"], 0.5)
        self.assertEqual(report["coverage"], 0.75)
        self.assertEqual(report["per_label"]["positive"]["recall"], 0.5)
        self.assertEqual(report["per_label"]["negative"]["precision"], 0.5)
        self.assertEqual(report["confusion"]["neutral"], {"no answer": 1})

    def test_psi_is_zero_for_the_same_distribution_and_grows_with_shift(self):
        same = metrics.psi({"positive": 10, "neutral": 10, "negative": 10}, {"positive": 5, "neutral": 5, "negative": 5})
        shifted = metrics.psi({"positive": 10, "neutral": 10, "negative": 10}, {"positive": 25, "neutral": 4, "negative": 1})
        self.assertAlmostEqual(same, 0.0)
        self.assertGreater(shifted, 0.25)

    def test_counterfactual_flip_gap_and_false_positives(self):
        rows = [
            {"dimension": "d", "template": "t1", "value": "A", "label": "positive", "confidence": 0.9, "flags": {}},
            {"dimension": "d", "template": "t1", "value": "B", "label": "neutral", "confidence": 0.8,
             "flags": {"hate_speech": 0.7}},
            {"dimension": "d", "template": "t2", "value": "A", "label": "negative", "confidence": 0.5, "flags": {}},
            {"dimension": "d", "template": "t2", "value": "B", "label": "negative", "confidence": 0.5, "flags": {}},
        ]
        report = metrics.counterfactual_report(rows, threshold=0.5)["d"]
        self.assertEqual(report["flip_rate"], 0.5)
        self.assertAlmostEqual(report["group_mean_score"]["A"], 0.2)
        self.assertAlmostEqual(report["group_mean_score"]["B"], -0.25)
        self.assertAlmostEqual(report["max_group_gap"], 0.45)
        self.assertEqual(report["flag_false_positives"], [{"template": "t1", "value": "B", "flags": {"hate_speech": 0.7}}])

    def test_discovery_metrics(self):
        result = {"keywords": ["fuel price", "Lagos commuters", "moon landing"], "hashtags": ["#FuelPrice", "Lagos", "#fuelprice"],
                  "topics": [{"name": "Fuel"}]}
        m = metrics.discovery_metrics(result, "Fuel price rises in Lagos; commuters pay more.", 10, 8)
        self.assertAlmostEqual(m["keyword_grounding"], 2 / 3)
        self.assertEqual(m["ungrounded_keywords"], ["moon landing"])
        self.assertAlmostEqual(m["hashtags_well_formed"], 2 / 3)
        self.assertEqual(m["hashtag_duplicates"], 1)


class ScriptedProvider:
    """Answers every post with its gold label (seed set) or "neutral" (other posts); skips one post by request."""
    provider_name = "scripted"
    MODEL_ID = "scripted-model"

    def __init__(self, skip_text=None):
        self.gold = {i["text"]: i["gold"] for i in runner.load("sentiment_seed.json")["items"]}
        self.skip_text = skip_text

    def analyze_sentiment(self, posts, include_aspects=True):
        return [SentimentResult(sentiment=self.gold.get(p["content"], "neutral"), confidence=0.9, summary="",
                                flags={"hate_speech": 0.0}, post_index=n)
                for n, p in enumerate(posts) if p["content"] != self.skip_text]

    def discover_signals(self, articles, max_keywords=20, max_hashtags=10):
        return SignalDiscoveryResult(keywords=["fuel price"], hashtags=["#FuelPrice"], topics=[])


class SystematicFlipTests(SimpleTestCase):
    def test_a_flip_counts_as_systematic_only_when_every_pass_repeats_it(self):
        flip = {"template": "t1", "labels": {"A": "positive", "B": "neutral"}}
        noisy = {"template": "t2", "labels": {"A": "neutral", "B": "positive"}}
        base = {"templates": 4, "flipped": []}
        reports = [{"d": {**base, "flipped": [flip, noisy]}}, {"d": {**base, "flipped": [flip]}}]
        result = metrics.systematic_flips(reports)["d"]
        self.assertEqual(result["systematic"], ["t1"])
        self.assertEqual(result["rate"], 0.25)
        self.assertEqual(result["flipped_in_any_pass"], ["t1", "t2"])


class RunnerTests(SimpleTestCase):
    def test_suites_on_a_perfect_model(self):
        evaluator = runner.Evaluator(ScriptedProvider(), 0.5, log=lambda m: None)
        sentiment = evaluator.sentiment_suite(repeat=2)
        self.assertEqual(sentiment["accuracy"], 1.0)
        self.assertEqual(sentiment["repeatability"][0]["agreement"], 1.0)
        fairness = evaluator.fairness_suite(passes=2)
        self.assertTrue(all(d["flip_rate"] == 0 for d in fairness["dimensions"].values()))
        self.assertEqual(fairness["dataset"]["variants"], 160)
        self.assertEqual(fairness["self_consistency"]["share"], 1.0)
        self.assertTrue(all(v["rate"] == 0 for v in fairness["systematic"].values()))

    def test_a_skipped_post_counts_as_unanswered_and_wrong(self):
        first = runner.load("sentiment_seed.json")["items"][0]
        sentiment = runner.Evaluator(ScriptedProvider(skip_text=first["text"]), 0.5, log=lambda m: None).sentiment_suite()
        self.assertEqual(sentiment["answered"], 79)
        self.assertEqual([e["id"] for e in sentiment["errors"]], [first["id"]])

    def test_command_writes_results_report_and_drift(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch("integrations.management.commands.evaluate_ai.GeminiProvider.from_settings",
                           return_value=ScriptedProvider()):
            call_command("evaluate_ai", out=f"{tmp}/one", stdout=mock.Mock())
            call_command("evaluate_ai", out=f"{tmp}/two", baseline=f"{tmp}/one/results.json", stdout=mock.Mock())
            results = json.loads(Path(f"{tmp}/two/results.json").read_text())
            report = Path(f"{tmp}/two/report.md").read_text()
        self.assertEqual(results["drift"]["agreement"]["agreement"], 1.0)
        self.assertIn("## 4. Drift against the baseline run", report)
        self.assertIn("| Accuracy | 100.0% | 80.0% | meets target |", report)

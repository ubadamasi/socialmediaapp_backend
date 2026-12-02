"""The AI evaluation's metrics and runner, with a scripted AI service (no model is called)."""
import json
import tempfile
from pathlib import Path
from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, override_settings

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

    def __init__(self, skip_text=None):
        self.gold = {i["text"]: i["gold"] for i in runner.load("sentiment_seed.json")["items"]}
        self.skip_text = skip_text

    def served_models(self, task=None):
        return [{"model": "scripted-model", "build": "0123456789ab"}]

    def model_for(self, task):
        return None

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
                mock.patch("integrations.management.commands.evaluate_ai.AIAnalysisService.from_settings",
                           return_value=ScriptedProvider()) as from_settings:
            call_command("evaluate_ai", out=f"{tmp}/one", stdout=mock.Mock())
            call_command("evaluate_ai", out=f"{tmp}/two", baseline=f"{tmp}/one/results.json", model="bsa-ai-2",
                         stdout=mock.Mock())
            results = json.loads(Path(f"{tmp}/two/results.json").read_text())
            report = Path(f"{tmp}/two/report.md").read_text()
        self.assertEqual(from_settings.call_args_list, [mock.call(model=None), mock.call(model="bsa-ai-2")])
        self.assertEqual(results["drift"]["agreement"]["agreement"], 1.0)
        self.assertEqual(results["model"], "scripted-model")
        self.assertEqual(results["service"], "BeeSoft Social API")
        self.assertEqual(results["requested_model"], "bsa-ai-2")
        self.assertIn("## 4. Drift against the baseline run", report)
        self.assertIn("| Accuracy | 100.0% | 80.0% | meets target |", report)
        self.assertIn("model scripted-model (build 0123456789ab), requested bsa-ai-2", report)

    def test_default_folder_is_named_after_the_model_that_answered(self):
        with tempfile.TemporaryDirectory() as tmp, override_settings(BASE_DIR=Path(tmp)), \
                mock.patch("integrations.management.commands.evaluate_ai.AIAnalysisService.from_settings",
                           return_value=ScriptedProvider()):
            call_command("evaluate_ai", suites="discovery", stdout=mock.Mock())
            folders = [p.name for p in (Path(tmp) / "compliance" / "evidence" / "ai-eval").iterdir()]
        self.assertEqual(len(folders), 1)
        self.assertRegex(folders[0], r"^\d{4}-\d{2}-\d{2}_scripted-model$")

    def test_an_unwritable_folder_stops_the_run_before_any_request(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch("integrations.management.commands.evaluate_ai.AIAnalysisService.from_settings",
                           return_value=mock.Mock()) as from_settings:
            blocker = Path(tmp) / "file"
            blocker.write_text("")
            with self.assertRaises(CommandError):
                call_command("evaluate_ai", out=str(blocker / "out"), stdout=mock.Mock())
        made = [name for name, _, _ in from_settings.return_value.method_calls if name != "model_for"]
        self.assertEqual(made, [])

    @override_settings(BEESOFT_SOCIAL_API_URL="", BEESOFT_SOCIAL_API_KEY="")
    def test_an_unconfigured_service_or_a_bad_alias_is_a_command_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesMessage(CommandError, "BEESOFT_SOCIAL_API_URL"):
                call_command("evaluate_ai", out=tmp, stdout=mock.Mock())
            with override_settings(BEESOFT_SOCIAL_API_URL="https://social-api.test", BEESOFT_SOCIAL_API_KEY="k"), \
                    self.assertRaisesMessage(CommandError, "not a model alias"):
                call_command("evaluate_ai", out=tmp, model="Not An Alias", stdout=mock.Mock())

    def test_a_bad_model_pin_in_the_settings_stops_the_run_before_any_request(self):
        configured = dict(BEESOFT_SOCIAL_API_URL="https://social-api.test", BEESOFT_SOCIAL_API_KEY="k")
        for name in ("SENTINEL_AI_MODEL", "SENTINEL_AI_SENTIMENT_MODEL", "SENTINEL_AI_DISCOVERY_MODEL",
                     "SENTINEL_AI_NARRATIVE_MODEL"):
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp, \
                    override_settings(**configured, **{name: "Not An Alias"}), \
                    mock.patch("integrations.ai.analysis.AIAnalysisService._generate") as generate:
                with self.assertRaisesMessage(CommandError, name):
                    call_command("evaluate_ai", out=f"{tmp}/out", stdout=mock.Mock())
                generate.assert_not_called()
                self.assertFalse(Path(f"{tmp}/out").exists())
        # --model wins over the settings, so a bad pin does not matter then.
        with tempfile.TemporaryDirectory() as tmp, \
                override_settings(**configured, SENTINEL_AI_MODEL="Not An Alias"), \
                mock.patch("integrations.management.commands.evaluate_ai.runner.Evaluator") as evaluator:
            evaluator.return_value.sentiment_suite.return_value = {}
            call_command("evaluate_ai", out=f"{tmp}/out", model="bsa-ai-2", suites="sentiment", stdout=mock.Mock())

"""
Every stored AI result names what produced it (raw_result["ai"]): the service, the task, the model alias and the build
the BeeSoft Social API reported for the answer. Failures are stored in Sentinel's own neutral words.
"""
from unittest import mock

from django.test import TestCase
from django.utils import timezone

from analysis.models import AnalysisResult
from core.enums import AnalysisType
from flows.engine.base import FlowContext
from flows.tasks import narrative_analysis, sentiment_analysis, signal_discovery
from integrations.testing import error_response, fake_social_api, sent_json
from listening.models import ListeningSession, SocialPost
from signals.models import Signal

OUTPUTS = {
    "discovery": {"keywords": ["fuel price"], "hashtags": ["#FuelPrice"], "topics": [], "keyword_scores": []},
    "sentiment": [{"post_number": 1, "sentiment": "negative", "confidence": 0.9}],
    "narrative": {"dominant_narratives": ["Fuel costs"], "themes": [], "entities": [], "summary": "Fuel costs."},
}


class FakeAI:
    """Answers each AI request as the service does, with the next (alias, build) identity (the last one repeats)."""

    def __init__(self, *identities):
        self.identities = list(identities)
        self.bodies = []

    def __call__(self, request):
        body = sent_json(request)
        self.bodies.append(body)
        alias, build = self.identities.pop(0) if len(self.identities) > 1 else self.identities[0]
        return {"task": body["task"], "output": OUTPUTS[body["task"]], "model": {"alias": alias, "build": build},
                "usage": {"input_tokens": None, "output_tokens": None, "upstream_ms": 5, "attempts": 1},
                "schema_adjustments": []}


class StepProvenanceTests(TestCase):
    def setUp(self):
        self.session = ListeningSession.objects.create(name="s", flow_type="autonomous")
        self.context = FlowContext(flow_execution_id="f", listening_session_id=str(self.session.id))

    def run_step(self, step, handler):
        with mock.patch("integrations.client.get_client", return_value=fake_social_api(handler)):
            step.execute_step(self.context)

    def stored(self, analysis_type):
        return AnalysisResult.objects.get(analysis_type=analysis_type.value, listening_session=self.session)

    def test_discovery_records_the_service_model_and_build(self):
        self.context.news_articles = [{"title": "Fuel price rises", "description": "d", "content": "c"}]
        self.run_step(signal_discovery, FakeAI(("bsa-ai-1", "3f9a1c2b7d4e")))
        self.assertEqual(self.stored(AnalysisType.SIGNAL_DISCOVERY).raw_result["ai"],
                         {"service": "beesoft-social-api", "task": "discovery", "model": "bsa-ai-1",
                          "build": "3f9a1c2b7d4e"})

    def test_narrative_records_the_service_model_and_build(self):
        self.context.social_posts = [{"platform": "twitter", "content": "Queues at the pump again"}]
        self.run_step(narrative_analysis, FakeAI(("bsa-ai-2", "0a1b2c3d4e5f")))
        self.assertEqual(self.stored(AnalysisType.NARRATIVE).raw_result["ai"],
                         {"service": "beesoft-social-api", "task": "narrative", "model": "bsa-ai-2",
                          "build": "0a1b2c3d4e5f"})

    def test_a_step_answered_by_two_models_records_both(self):
        signal = Signal.objects.create(keyword="fuel", listening_session=self.session)
        for n in range(11):  # two requests: 10 posts, then 1
            SocialPost.objects.create(post_id=f"p{n}", platform="twitter", content=f"post {n}",
                                      published_at=timezone.now(), listening_session=self.session, signal=signal)
        fake = FakeAI(("bsa-ai-1", "3f9a1c2b7d4e"), ("bsa-ai-2", "0a1b2c3d4e5f"))
        self.run_step(sentiment_analysis, fake)
        self.assertEqual(len(fake.bodies), 2)
        self.assertEqual(self.stored(AnalysisType.SENTIMENT).raw_result["ai"],
                         {"service": "beesoft-social-api", "task": "sentiment", "model": "bsa-ai-2",
                          "build": "0a1b2c3d4e5f",
                          "models": [{"model": "bsa-ai-1", "build": "3f9a1c2b7d4e"},
                                     {"model": "bsa-ai-2", "build": "0a1b2c3d4e5f"}]})

    def test_a_failure_is_stored_in_neutral_words(self):
        """The service's own text (here naming some upstream) never reaches a stored summary or error."""
        def handler(request):
            return error_response("upstream_error", 502, request, reason="invalid_output",
                                  message="UpstreamCo model said: quota for project acme-123 exceeded")

        self.context.social_posts = [{"platform": "twitter", "content": "Queues at the pump again"}]
        self.run_step(narrative_analysis, handler)
        stored = self.stored(AnalysisType.NARRATIVE)
        self.assertIn("BeeSoft Social API", stored.summary)
        for text in (stored.summary, str(stored.raw_result), str(self.context.errors)):
            self.assertNotIn("UpstreamCo", text)
            self.assertNotIn("acme-123", text)

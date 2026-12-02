"""Author profiling (the enrichment step) stays off platform-wide until the DPIA approves it."""
from types import SimpleNamespace
from unittest import mock

from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from flows.engine.base import FlowContext
from flows.tasks import enrichment, sentiment_analysis
from integrations.ai.analysis import AIAnalysisService
from integrations.testing import fake_social_api
from listening.models import ListeningSession, SocialPost
from signals.models import Signal


class EnrichmentGateTests(SimpleTestCase):
    def context(self):
        return SimpleNamespace(listening_session_id="s1", config={"enable_enrichment": True},
                               social_posts=[{"author_username": "someone"}], add_error=mock.Mock())

    @override_settings(ENRICHMENT_ENABLED=False)
    def test_off_platform_wide_even_when_the_flow_asks(self):
        with mock.patch.object(enrichment, "ProviderRegistry") as registry:
            enrichment.execute_step(self.context())
        registry.assert_not_called()

    @override_settings(ENRICHMENT_ENABLED=True)
    def test_on_when_approved(self):
        with mock.patch.object(enrichment, "ProviderRegistry", side_effect=RuntimeError("reached")):
            context = self.context()
            enrichment.execute_step(context)
        context.add_error.assert_called_once()


class CapturingAI:
    """Answers every AI request with an empty result and keeps the raw request bodies, as sent."""

    def __init__(self):
        self.raw = []

    def __call__(self, request):
        self.raw.append(request.content.decode("utf-8"))
        task = "sentiment" if '"task":"sentiment"' in self.raw[-1] else "narrative"
        return {"task": task, "output": [] if task == "sentiment" else {},
                "model": {"alias": "bsa-ai-1", "build": "3f9a1c2b7d4e"}, "usage": {}, "schema_adjustments": []}


class PromptMinimisationTests(TestCase):
    """Requests to the AI service carry the post text and platform only: never the author or Sentinel's ids."""

    POST = {"content": "Fuel is scarce", "platform": "twitter", "author_username": "private_person_99",
            "author": "private_person_99", "_post_id": "4c1d0e7a-0000-4000-8000-00000000abcd"}

    def assert_minimal(self, body):
        self.assertIn("Fuel is scarce", body)
        self.assertNotIn("private_person_99", body)
        self.assertNotIn("4c1d0e7a", body)

    def test_sentiment_and_narrative_requests_carry_no_author_or_post_id(self):
        fake = CapturingAI()
        service = AIAnalysisService(fake_social_api(fake))
        service.analyze_sentiment([dict(self.POST)])
        service.analyze_narrative([dict(self.POST)])
        self.assertEqual(len(fake.raw), 2)
        for body in fake.raw:
            self.assert_minimal(body)

    def test_the_sentiment_step_sends_no_author_handle_or_post_id(self):
        """Also for post text stored by earlier versions, which began with an "@<handle> on X" line."""
        session = ListeningSession.objects.create(name="s", flow_type="directed")
        signal = Signal.objects.create(keyword="fuel", listening_session=session)
        post = SocialPost.objects.create(post_id="p1", platform="twitter", author_username="private_person_99",
                                         content="@private_person_99 on X\n\nFuel is scarce",
                                         published_at=timezone.now(), listening_session=session, signal=signal)
        fake = CapturingAI()
        with mock.patch("integrations.client.get_client", return_value=fake_social_api(fake)):
            sentiment_analysis.execute_step(FlowContext(flow_execution_id="f", listening_session_id=str(session.id)))
        self.assertEqual(len(fake.raw), 1)
        self.assert_minimal(fake.raw[0])
        self.assertNotIn(str(post.id), fake.raw[0])


class SignalEnrichmentGateTests(SimpleTestCase):
    """The console's "Enrich Signal" path is closed too while author profiling is switched off."""

    @override_settings(ENRICHMENT_ENABLED=False)
    def test_queued_task_does_nothing_when_off(self):
        from signals import tasks
        with mock.patch.object(tasks, "ProviderRegistry") as registry:
            result = tasks.enrich_signal_posts("00000000-0000-0000-0000-000000000000", {})
        self.assertEqual(result["skipped"], "enrichment_disabled")
        registry.assert_not_called()

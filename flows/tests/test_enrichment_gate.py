"""Author profiling (the enrichment step) stays off platform-wide until the DPIA approves it."""
from types import SimpleNamespace
from unittest import mock

from django.test import SimpleTestCase, override_settings

from flows.tasks import enrichment
from integrations.ai.gemini import GeminiProvider
from integrations.base.provider import ProviderConfig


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


class PromptMinimisationTests(SimpleTestCase):
    def test_ai_prompts_carry_no_author_handle(self):
        provider = GeminiProvider(ProviderConfig(api_key="test-key"))
        text = provider._format_posts([{"content": "Fuel is scarce", "platform": "twitter",
                                        "author_username": "private_person_99"}])
        self.assertIn("Fuel is scarce", text)
        self.assertNotIn("private_person_99", text)


class SignalEnrichmentGateTests(SimpleTestCase):
    """The console's "Enrich Signal" path is closed too while author profiling is switched off."""

    @override_settings(ENRICHMENT_ENABLED=False)
    def test_queued_task_does_nothing_when_off(self):
        from signals import tasks
        with mock.patch.object(tasks, "ProviderRegistry") as registry:
            result = tasks.enrich_signal_posts("00000000-0000-0000-0000-000000000000", {})
        self.assertEqual(result["skipped"], "enrichment_disabled")
        registry.assert_not_called()

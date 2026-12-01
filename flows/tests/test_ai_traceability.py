"""Every stored AI result names the provider and model that produced it."""
from types import SimpleNamespace

from django.test import SimpleTestCase

from integrations.ai.gemini import GeminiProvider
from integrations.base.ai import model_info
from integrations.base.provider import ProviderConfig


class ModelInfoTests(SimpleTestCase):
    def test_names_provider_task_model(self):
        provider = GeminiProvider(ProviderConfig(api_key="k", extra={"model": "gemini-3.5-flash-lite",
                                                                     "models": {"sentiment": "gemini-3.6-flash"}}))
        self.assertEqual(model_info(provider, "sentiment"),
                         {"provider": "gemini", "model": "gemini-3.6-flash", "task": "sentiment"})
        self.assertEqual(model_info(provider, "discovery")["model"], "gemini-3.5-flash-lite")

    def test_providers_without_per_task_models(self):
        legacy = SimpleNamespace(provider_name="other", MODEL_ID="m1")
        self.assertEqual(model_info(legacy, "narrative"), {"provider": "other", "model": "m1", "task": "narrative"})

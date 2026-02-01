"""Integrations app configuration."""
from django.apps import AppConfig


class IntegrationsConfig(AppConfig):
    """Configuration for the integrations app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'integrations'

    def ready(self):
        """Register all providers when the app is ready."""
        from .registry import ProviderRegistry
        from .news import NewsdataProvider
        from .social import ForumScoutProvider
        from .ai import GeminiProvider
        from .scraping import ApifyProvider

        # Register news providers
        ProviderRegistry.register_news("newsdata", NewsdataProvider)

        # Register social listening providers
        ProviderRegistry.register_social("forumscout", ForumScoutProvider)

        # Register AI analysis providers
        ProviderRegistry.register_ai("gemini", GeminiProvider)

        # Register scraping providers
        ProviderRegistry.register_scraping("apify", ApifyProvider)

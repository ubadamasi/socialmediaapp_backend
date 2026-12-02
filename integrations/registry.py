"""
Where the flow steps get their integration services.

Every capability is served by the BeeSoft Social API, so there is nothing to choose: each getter returns a new service
bound to this process's client (integrations.client.get_client(), the one patch target for tests). The getters raise
ServiceConfigurationError when the service is not configured, which fails the steps that need it.

Callers use `ProviderRegistry().get_news_provider()` and so on; tests patch `<module>.ProviderRegistry`.
"""
from integrations import client as social_api

from .ai.analysis import AIAnalysisService
from .base.ai import AIAnalysisProviderInterface
from .base.news import NewsProviderInterface
from .base.scraping import ScrapingProviderInterface
from .base.social import SocialListeningProviderInterface
from .services import NewsService, ScrapingService, SocialService


class ProviderRegistry:
    """The integration services. Each call returns a fresh service (an AI service records which model answered)."""

    @staticmethod
    def get_news_provider() -> NewsProviderInterface:
        return NewsService(social_api.get_client())

    @staticmethod
    def get_social_provider() -> SocialListeningProviderInterface:
        return SocialService(social_api.get_client())

    @staticmethod
    def get_ai_provider() -> AIAnalysisProviderInterface:
        return AIAnalysisService(social_api.get_client())

    @staticmethod
    def get_scraping_provider() -> ScrapingProviderInterface:
        return ScrapingService(social_api.get_client())

    @staticmethod
    def clear_cache() -> None:
        """Drop the process's client, so the next service is built from the current settings."""
        social_api.reset_client()

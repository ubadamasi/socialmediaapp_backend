"""
Provider registry for managing service provider implementations.

The registry allows dynamic registration and lookup of providers,
enabling easy swapping of implementations.
"""
from typing import Dict, Type, Optional
import logging

from django.conf import settings

from .base.provider import BaseProvider
from .base.news import NewsProviderInterface
from .base.social import SocialListeningProviderInterface
from .base.ai import AIAnalysisProviderInterface
from .base.scraping import ScrapingProviderInterface
from .exceptions import ProviderNotFoundError, ProviderConfigurationError

logger = logging.getLogger("sentinel.integrations")


class ProviderRegistry:
    """
    Registry for service providers.

    Manages registration and retrieval of provider implementations.
    Thread-safe singleton pattern.
    """

    _instance: Optional["ProviderRegistry"] = None
    _initialized: bool = False

    # Provider type registries
    _news_providers: Dict[str, Type[NewsProviderInterface]] = {}
    _social_providers: Dict[str, Type[SocialListeningProviderInterface]] = {}
    _ai_providers: Dict[str, Type[AIAnalysisProviderInterface]] = {}
    _scraping_providers: Dict[str, Type[ScrapingProviderInterface]] = {}

    # Cached instances
    _instances: Dict[str, BaseProvider] = {}

    def __new__(cls) -> "ProviderRegistry":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def register_news(cls, name: str, provider_class: Type[NewsProviderInterface]) -> None:
        """
        Register a news provider implementation.

        Args:
            name: Provider identifier (e.g., "newsdata").
            provider_class: Provider class implementing NewsProviderInterface.
        """
        cls._news_providers[name] = provider_class
        logger.debug(f"Registered news provider: {name}")

    @classmethod
    def register_social(cls, name: str, provider_class: Type[SocialListeningProviderInterface]) -> None:
        """
        Register a social listening provider implementation.

        Args:
            name: Provider identifier (e.g., "forumscout").
            provider_class: Provider class implementing SocialListeningProviderInterface.
        """
        cls._social_providers[name] = provider_class
        logger.debug(f"Registered social provider: {name}")

    @classmethod
    def register_ai(cls, name: str, provider_class: Type[AIAnalysisProviderInterface]) -> None:
        """
        Register an AI analysis provider implementation.

        Args:
            name: Provider identifier (e.g., "gemini").
            provider_class: Provider class implementing AIAnalysisProviderInterface.
        """
        cls._ai_providers[name] = provider_class
        logger.debug(f"Registered AI provider: {name}")

    @classmethod
    def register_scraping(cls, name: str, provider_class: Type[ScrapingProviderInterface]) -> None:
        """
        Register a scraping provider implementation.

        Args:
            name: Provider identifier (e.g., "apify").
            provider_class: Provider class implementing ScrapingProviderInterface.
        """
        cls._scraping_providers[name] = provider_class
        logger.debug(f"Registered scraping provider: {name}")

    @classmethod
    def get_news_provider(cls, name: Optional[str] = None) -> NewsProviderInterface:
        """
        Get a news provider instance.

        Args:
            name: Provider name. If None, uses default from settings.

        Returns:
            Configured provider instance.

        Raises:
            ProviderNotFoundError: If provider is not registered.
        """
        name = name or getattr(settings, "PROVIDER_CONFIG", {}).get("news", "newsdata")
        cache_key = f"news:{name}"

        if cache_key not in cls._instances:
            if name not in cls._news_providers:
                raise ProviderNotFoundError(name, "news")
            provider_class = cls._news_providers[name]
            cls._instances[cache_key] = provider_class.from_settings()

        return cls._instances[cache_key]

    @classmethod
    def get_social_provider(cls, name: Optional[str] = None) -> SocialListeningProviderInterface:
        """
        Get a social listening provider instance.

        Args:
            name: Provider name. If None, uses default from settings.

        Returns:
            Configured provider instance.

        Raises:
            ProviderNotFoundError: If provider is not registered.
        """
        name = name or getattr(settings, "PROVIDER_CONFIG", {}).get("social", "forumscout")
        cache_key = f"social:{name}"

        if cache_key not in cls._instances:
            if name not in cls._social_providers:
                raise ProviderNotFoundError(name, "social")
            provider_class = cls._social_providers[name]
            cls._instances[cache_key] = provider_class.from_settings()

        return cls._instances[cache_key]

    @classmethod
    def get_ai_provider(cls, name: Optional[str] = None) -> AIAnalysisProviderInterface:
        """
        Get an AI analysis provider instance.

        Args:
            name: Provider name. If None, uses default from settings.

        Returns:
            Configured provider instance.

        Raises:
            ProviderNotFoundError: If provider is not registered.
        """
        name = name or getattr(settings, "PROVIDER_CONFIG", {}).get("ai", "gemini")
        cache_key = f"ai:{name}"

        if cache_key not in cls._instances:
            if name not in cls._ai_providers:
                raise ProviderNotFoundError(name, "ai")
            provider_class = cls._ai_providers[name]
            cls._instances[cache_key] = provider_class.from_settings()

        return cls._instances[cache_key]

    @classmethod
    def get_scraping_provider(cls, name: Optional[str] = None) -> ScrapingProviderInterface:
        """
        Get a scraping provider instance.

        Args:
            name: Provider name. If None, uses default from settings.

        Returns:
            Configured provider instance.

        Raises:
            ProviderNotFoundError: If provider is not registered.
        """
        name = name or getattr(settings, "PROVIDER_CONFIG", {}).get("scraping", "apify")
        cache_key = f"scraping:{name}"

        if cache_key not in cls._instances:
            if name not in cls._scraping_providers:
                raise ProviderNotFoundError(name, "scraping")
            provider_class = cls._scraping_providers[name]
            cls._instances[cache_key] = provider_class.from_settings()

        return cls._instances[cache_key]

    @classmethod
    def clear_cache(cls) -> None:
        """Clear all cached provider instances."""
        cls._instances.clear()
        logger.debug("Provider instance cache cleared")

    @classmethod
    def list_providers(cls) -> Dict[str, list]:
        """
        List all registered providers by type.

        Returns:
            Dictionary of provider types to registered names.
        """
        return {
            "news": list(cls._news_providers.keys()),
            "social": list(cls._social_providers.keys()),
            "ai": list(cls._ai_providers.keys()),
            "scraping": list(cls._scraping_providers.keys()),
        }


# Convenience function for getting providers
def get_provider(provider_type: str, name: Optional[str] = None) -> BaseProvider:
    """
    Get a provider by type and name.

    Args:
        provider_type: Type of provider (news, social, ai, scraping).
        name: Provider name. If None, uses default from settings.

    Returns:
        Configured provider instance.

    Raises:
        ValueError: If provider type is invalid.
        ProviderNotFoundError: If provider is not registered.
    """
    registry = ProviderRegistry()

    getter_map = {
        "news": registry.get_news_provider,
        "social": registry.get_social_provider,
        "ai": registry.get_ai_provider,
        "scraping": registry.get_scraping_provider,
    }

    if provider_type not in getter_map:
        raise ValueError(f"Invalid provider type: {provider_type}")

    return getter_map[provider_type](name)

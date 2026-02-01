"""Base interfaces for service providers."""
from .provider import BaseProvider, ProviderConfig
from .news import NewsProviderInterface, NewsArticleData
from .social import SocialListeningProviderInterface, SocialPostData
from .ai import (
    AIAnalysisProviderInterface,
    SignalDiscoveryResult,
    SentimentResult,
    NarrativeResult,
)
from .scraping import (
    ScrapingProviderInterface,
    ScrapedProfileData,
    ScrapedThreadData,
)

__all__ = [
    "BaseProvider",
    "ProviderConfig",
    "NewsProviderInterface",
    "NewsArticleData",
    "SocialListeningProviderInterface",
    "SocialPostData",
    "AIAnalysisProviderInterface",
    "SignalDiscoveryResult",
    "SentimentResult",
    "NarrativeResult",
    "ScrapingProviderInterface",
    "ScrapedProfileData",
    "ScrapedThreadData",
]

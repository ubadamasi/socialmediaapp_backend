"""Interfaces and data classes of the integration services (news, social, AI, scraping)."""
from .provider import BaseProvider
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

"""The news, social and scraping services: the integration interfaces implemented over the BeeSoft Social API."""
from .news import NewsService
from .scraping import ScrapingService
from .social import SocialService

__all__ = ["NewsService", "SocialService", "ScrapingService"]

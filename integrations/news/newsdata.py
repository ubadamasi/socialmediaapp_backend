"""
Newsdata.io provider implementation.

Provides news ingestion from Newsdata.io API.
"""
import logging
from datetime import datetime
from typing import List, Optional

from django.conf import settings

from integrations.base.provider import ProviderConfig
from integrations.base.news import NewsProviderInterface, NewsArticleData
from integrations.exceptions import IntegrationError, ProviderConfigurationError
from common.utils import parse_datetime

logger = logging.getLogger("sentinel.integrations.newsdata")


class NewsdataProvider(NewsProviderInterface):
    """
    Newsdata.io implementation of NewsProviderInterface.

    Uses the newsdataapi Python SDK for API communication.
    """

    provider_name = "newsdata"

    def __init__(self, config: ProviderConfig):
        """Initialize with configuration."""
        super().__init__(config)
        self._client = None

    def _validate_config(self) -> None:
        """Validate that API key is provided."""
        if not self.config.api_key:
            raise ProviderConfigurationError(
                "Newsdata API key is required",
                provider=self.provider_name,
            )

    def _get_client(self):
        """Lazy initialization of the API client."""
        if self._client is None:
            try:
                from newsdataapi import NewsDataApiClient
                self._client = NewsDataApiClient(apikey=self.config.api_key)
            except ImportError:
                raise IntegrationError(
                    "newsdataapi package is not installed",
                    provider=self.provider_name,
                )
        return self._client

    def health_check(self) -> bool:
        """Check API connectivity with minimal request."""
        try:
            client = self._get_client()
            response = client.news_api(country="ng", size=1)
            return response.get("status") == "success"
        except Exception as e:
            logger.warning(f"Health check failed: {e}")
            return False

    @classmethod
    def from_settings(cls) -> "NewsdataProvider":
        """Create provider from Django settings."""
        api_key = getattr(settings, "NEWSDATA_API_KEY", "")
        if not api_key:
            raise ProviderConfigurationError(
                "NEWSDATA_API_KEY not configured in settings",
                provider="newsdata",
            )
        config = ProviderConfig(api_key=api_key)
        return cls(config)

    def fetch_latest(
        self,
        country: str = "ng",
        category: Optional[str] = None,
        keywords: Optional[List[str]] = None,
        page_size: int = 50,
    ) -> List[NewsArticleData]:
        """Fetch latest news articles from Newsdata.io."""
        try:
            client = self._get_client()

            # Build request parameters
            # Free tier allows size up to 10
            params = {
                "country": country,
                "size": min(page_size, 10),
            }
            if category:
                params["category"] = category
            if keywords:
                # Join keywords with OR for broader search
                params["q"] = " OR ".join(keywords)

            logger.info(f"Fetching news with params: {params}")
            response = client.news_api(**params)

            if response.get("status") != "success":
                raise IntegrationError(
                    f"Newsdata API error: {response.get('message', 'Unknown error')}",
                    provider=self.provider_name,
                )

            return self._normalize_response(response)

        except IntegrationError:
            raise
        except Exception as e:
            logger.error(f"Failed to fetch news: {e}")
            raise IntegrationError(
                f"Failed to fetch news: {str(e)}",
                provider=self.provider_name,
                original_error=e,
            )

    def fetch_by_query(
        self,
        query: str,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        page_size: int = 50,
    ) -> List[NewsArticleData]:
        """Search news articles by query string."""
        try:
            client = self._get_client()

            # Free tier allows size up to 10
            params = {
                "q": query,
                "size": min(page_size, 10),
            }

            # Use archive API if date range is specified
            if from_date or to_date:
                if from_date:
                    params["from_date"] = from_date.strftime("%Y-%m-%d")
                if to_date:
                    params["to_date"] = to_date.strftime("%Y-%m-%d")

                logger.info(f"Fetching archived news with params: {params}")
                response = client.archive_api(**params)
            else:
                logger.info(f"Fetching news by query: {query}")
                response = client.news_api(**params)

            if response.get("status") != "success":
                raise IntegrationError(
                    f"Newsdata API error: {response.get('message', 'Unknown error')}",
                    provider=self.provider_name,
                )

            return self._normalize_response(response)

        except IntegrationError:
            raise
        except Exception as e:
            logger.error(f"Failed to search news: {e}")
            raise IntegrationError(
                f"Failed to search news: {str(e)}",
                provider=self.provider_name,
                original_error=e,
            )

    def _normalize_response(self, response: dict) -> List[NewsArticleData]:
        """Normalize API response to NewsArticleData objects."""
        articles = []
        results = response.get("results", []) or []

        for item in results:
            try:
                # Parse publication date
                pub_date = parse_datetime(item.get("pubDate", ""))
                if not pub_date:
                    pub_date = datetime.now()

                # Extract category (can be a list)
                category = None
                categories = item.get("category", [])
                if categories and isinstance(categories, list):
                    category = categories[0]

                article = NewsArticleData(
                    article_id=item.get("article_id", ""),
                    title=item.get("title", ""),
                    description=item.get("description"),
                    content=item.get("content"),
                    source_name=item.get("source_name", ""),
                    source_url=item.get("link", ""),
                    published_at=pub_date,
                    category=category,
                    keywords=item.get("keywords", []) or [],
                    image_url=item.get("image_url"),
                    language=item.get("language", "en"),
                    country=item.get("country", ["ng"])[0] if item.get("country") else "ng",
                    raw_data=item,
                )
                articles.append(article)

            except Exception as e:
                logger.warning(f"Failed to normalize article: {e}")
                continue

        logger.info(f"Normalized {len(articles)} articles")
        return articles

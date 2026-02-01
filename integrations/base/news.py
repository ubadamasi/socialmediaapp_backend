"""
News provider interface for news ingestion services.

Defines the contract for fetching news articles from external sources.
"""
from abc import abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from .provider import BaseProvider


@dataclass
class NewsArticleData:
    """
    Normalized news article data structure.

    This dataclass provides a consistent format for news articles
    regardless of the source provider.
    """
    article_id: str
    title: str
    source_name: str
    source_url: str
    published_at: datetime
    description: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    keywords: List[str] = field(default_factory=list)
    image_url: Optional[str] = None
    language: str = "en"
    country: str = "ng"
    raw_data: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "article_id": self.article_id,
            "title": self.title,
            "description": self.description,
            "content": self.content,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "category": self.category,
            "keywords": self.keywords,
            "image_url": self.image_url,
            "language": self.language,
            "country": self.country,
        }


class NewsProviderInterface(BaseProvider):
    """
    Abstract interface for news ingestion providers.

    All news provider implementations must inherit from this class
    and implement the abstract methods.
    """

    @abstractmethod
    def fetch_latest(
        self,
        country: str = "ng",
        category: Optional[str] = None,
        keywords: Optional[List[str]] = None,
        page_size: int = 50,
    ) -> List[NewsArticleData]:
        """
        Fetch the latest news articles.

        Args:
            country: ISO country code to filter news.
            category: News category filter (business, politics, etc.).
            keywords: Keywords to search for in articles.
            page_size: Maximum number of articles to return.

        Returns:
            List of normalized news articles.

        Raises:
            IntegrationError: If the API request fails.
        """
        pass

    @abstractmethod
    def fetch_by_query(
        self,
        query: str,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        page_size: int = 50,
    ) -> List[NewsArticleData]:
        """
        Search news articles by query string.

        Args:
            query: Search query string.
            from_date: Start date for search range.
            to_date: End date for search range.
            page_size: Maximum number of articles to return.

        Returns:
            List of matching news articles.

        Raises:
            IntegrationError: If the API request fails.
        """
        pass

    def fetch_by_keywords(
        self,
        keywords: List[str],
        country: str = "ng",
        page_size: int = 50,
    ) -> List[NewsArticleData]:
        """
        Convenience method to fetch news by multiple keywords.

        Args:
            keywords: List of keywords to search.
            country: ISO country code.
            page_size: Maximum number of articles.

        Returns:
            List of matching news articles.
        """
        return self.fetch_latest(
            country=country,
            keywords=keywords,
            page_size=page_size,
        )

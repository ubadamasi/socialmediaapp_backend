"""
Social listening interface for social media monitoring.

Defines the contract for searching and collecting social media posts (served by the BeeSoft Social API).
"""
from abc import abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from .provider import BaseProvider


@dataclass
class EngagementMetrics:
    """Engagement metrics for a social post."""
    likes: int = 0
    shares: int = 0
    comments: int = 0
    views: int = 0
    quotes: int = 0

    def to_dict(self) -> dict:
        return {
            "likes": self.likes,
            "shares": self.shares,
            "comments": self.comments,
            "views": self.views,
            "quotes": self.quotes,
        }

    @property
    def total(self) -> int:
        """Total engagement count."""
        return self.likes + self.shares + self.comments + self.quotes


@dataclass
class SocialPostData:
    """
    Normalized social media post data structure.

    This dataclass provides a consistent format for social posts
    regardless of the source platform.
    """
    post_id: str
    platform: str
    content: str
    author_id: str
    author_username: str
    published_at: datetime
    post_url: str
    author_display_name: Optional[str] = None
    engagement: EngagementMetrics = field(default_factory=EngagementMetrics)
    hashtags: List[str] = field(default_factory=list)
    mentions: List[str] = field(default_factory=list)
    media_urls: List[str] = field(default_factory=list)
    language: Optional[str] = None
    is_repost: bool = False
    raw_data: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "post_id": self.post_id,
            "platform": self.platform,
            "content": self.content,
            "author_id": self.author_id,
            "author_username": self.author_username,
            "author_display_name": self.author_display_name,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "post_url": self.post_url,
            "engagement": self.engagement.to_dict(),
            "hashtags": self.hashtags,
            "mentions": self.mentions,
            "media_urls": self.media_urls,
            "language": self.language,
            "is_repost": self.is_repost,
        }


class SocialListeningProviderInterface(BaseProvider):
    """
    Abstract interface for social media listening.

    Implementations must inherit from this class and implement the
    abstract methods.
    """

    @abstractmethod
    def search_twitter(
        self,
        keyword: str,
        sort_by: str = "relevance",
        page: int = 1,
        page_size: int = 50,
    ) -> List[SocialPostData]:
        """
        Search Twitter/X for posts matching a keyword.

        Args:
            keyword: Search term or hashtag.
            sort_by: Sort order (relevance, recent, popular).
            page: Number of result pages to fetch (1-10).
            page_size: Ignored: the service decides the page size.

        Returns:
            List of matching social posts.

        Raises:
            IntegrationError: If the API request fails.
        """
        pass

    @abstractmethod
    def search_instagram(
        self,
        keyword: str,
        sort_by: str = "relevance",
        page: int = 1,
        page_size: int = 50,
    ) -> List[SocialPostData]:
        """
        Search Instagram for posts matching a keyword/hashtag.

        Args:
            keyword: Search term or hashtag.
            sort_by: Sort order (relevance, recent, popular).
            page: Number of result pages to fetch (1-10).
            page_size: Ignored: the service decides the page size.

        Returns:
            List of matching social posts.

        Raises:
            IntegrationError: If the API request fails.
        """
        pass

    def search_all_platforms(
        self,
        keyword: str,
        sort_by: str = "relevance",
        page: int = 1,
        page_size: int = 50,
    ) -> List[SocialPostData]:
        """
        Search all supported platforms for posts matching a keyword.

        Args:
            keyword: Search term or hashtag.
            sort_by: Sort order (relevance, recent, popular).
            page: Number of result pages to fetch per platform (1-10).
            page_size: Ignored: the service decides the page size.

        Returns:
            Combined list of posts from all platforms.
        """
        results = []
        results.extend(self.search_twitter(keyword, sort_by, page, page_size))
        results.extend(self.search_instagram(keyword, sort_by, page, page_size))
        return results

"""
ForumScout provider implementation.

Provides social media listening via ForumScout API.
"""
import logging
from datetime import datetime
from typing import List

import httpx
from django.conf import settings

from integrations.base.provider import ProviderConfig
from integrations.base.social import (
    SocialListeningProviderInterface,
    SocialPostData,
    EngagementMetrics,
)
from integrations.exceptions import (
    IntegrationError,
    ProviderConfigurationError,
    RateLimitError,
    APIResponseError,
)
from common.utils import parse_datetime

logger = logging.getLogger("sentinel.integrations.forumscout")


class ForumScoutProvider(SocialListeningProviderInterface):
    """
    ForumScout implementation of SocialListeningProviderInterface.

    Uses httpx for API communication.
    """

    provider_name = "forumscout"
    BASE_URL = "https://forumscout.app/api"

    def __init__(self, config: ProviderConfig):
        """Initialize with configuration."""
        super().__init__(config)
        self._client = None

    def _validate_config(self) -> None:
        """Validate that API key is provided."""
        if not self.config.api_key:
            raise ProviderConfigurationError(
                "ForumScout API key is required",
                provider=self.provider_name,
            )

    def _get_client(self) -> httpx.Client:
        """Get or create HTTP client."""
        if self._client is None:
            self._client = httpx.Client(
                headers={
                    "X-API-Key": self.config.api_key,
                    "Content-Type": "application/json",
                },
                timeout=self.config.timeout,
            )
        return self._client

    def health_check(self) -> bool:
        """Check API connectivity with minimal request."""
        try:
            # ForumScout doesn't have a dedicated health endpoint
            # Use a minimal search to verify connectivity
            self.search_twitter("test", page_size=1)
            return True
        except Exception as e:
            logger.warning(f"Health check failed: {e}")
            return False

    @classmethod
    def from_settings(cls) -> "ForumScoutProvider":
        """Create provider from Django settings."""
        api_key = getattr(settings, "FORUMSCOUT_API_KEY", "")
        if not api_key:
            raise ProviderConfigurationError(
                "FORUMSCOUT_API_KEY not configured in settings",
                provider="forumscout",
            )
        config = ProviderConfig(api_key=api_key)
        return cls(config)

    def search_twitter(
        self,
        keyword: str,
        sort_by: str = "relevance",
        page: int = 1,
        page_size: int = 50,
    ) -> List[SocialPostData]:
        """Search Twitter/X for posts matching a keyword."""
        try:
            client = self._get_client()

            # Map sort_by to ForumScout's expected values
            sort_map = {
                "relevance": "Top",
                "recent": "Latest",
                "popular": "Top",
            }
            fs_sort = sort_map.get(sort_by.lower(), "Latest")

            params = {
                "keyword": keyword,
                "sort_by": fs_sort,
                "page": page,
            }

            logger.info(f"Searching Twitter with keyword: {keyword}")
            response = client.get(f"{self.BASE_URL}/x_search", params=params)

            self._handle_response_errors(response)

            data = response.json()
            return self._normalize_twitter_response(data)

        except (IntegrationError, RateLimitError, APIResponseError):
            raise
        except httpx.TimeoutException as e:
            logger.error(f"Twitter search timeout: {e}")
            raise IntegrationError(
                f"Request timeout: {str(e)}",
                provider=self.provider_name,
                original_error=e,
            )
        except Exception as e:
            logger.error(f"Twitter search failed: {e}")
            raise IntegrationError(
                f"Failed to search Twitter: {str(e)}",
                provider=self.provider_name,
                original_error=e,
            )

    def search_instagram(
        self,
        keyword: str,
        sort_by: str = "relevance",
        page: int = 1,
        page_size: int = 50,
    ) -> List[SocialPostData]:
        """Search Instagram for posts matching a hashtag."""
        try:
            client = self._get_client()

            # Map sort_by to ForumScout's expected values
            sort_map = {
                "relevance": "top",
                "recent": "recent",
                "popular": "top",
            }
            fs_sort = sort_map.get(sort_by.lower(), "recent")

            params = {
                "keyword": keyword,
                "sort_by": fs_sort,
                "page": page,
            }

            logger.info(f"Searching Instagram with keyword: {keyword}")
            response = client.get(f"{self.BASE_URL}/instagram_search", params=params)

            self._handle_response_errors(response)

            data = response.json()
            return self._normalize_instagram_response(data)

        except (IntegrationError, RateLimitError, APIResponseError):
            raise
        except httpx.TimeoutException as e:
            logger.error(f"Instagram search timeout: {e}")
            raise IntegrationError(
                f"Request timeout: {str(e)}",
                provider=self.provider_name,
                original_error=e,
            )
        except Exception as e:
            logger.error(f"Instagram search failed: {e}")
            raise IntegrationError(
                f"Failed to search Instagram: {str(e)}",
                provider=self.provider_name,
                original_error=e,
            )

    def _handle_response_errors(self, response: httpx.Response) -> None:
        """Handle HTTP response errors."""
        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After", "60")
            raise RateLimitError(
                "Rate limit exceeded",
                provider=self.provider_name,
                retry_after=int(retry_after),
            )

        if response.status_code >= 400:
            try:
                error_data = response.json()
            except Exception:
                error_data = {"message": response.text}

            raise APIResponseError(
                f"API error: {error_data.get('message', 'Unknown error')}",
                provider=self.provider_name,
                status_code=response.status_code,
                response_body=error_data,
            )

    def _normalize_twitter_response(self, data) -> List[SocialPostData]:
        """Normalize Twitter API response."""
        posts = []

        # Handle both list and dict responses
        if isinstance(data, list):
            results = data
        elif isinstance(data, dict):
            results = data.get("results", []) or []
        else:
            results = []

        for item in results:
            try:
                # ForumScout returns web search format with different keys
                # Keys: author, date, domain, snippet, source, title, url

                # Parse publication date
                pub_date = parse_datetime(item.get("date", "") or item.get("created_at", ""))
                if not pub_date:
                    pub_date = datetime.now()

                # Content is in 'snippet' or 'text'
                content = item.get("snippet", "") or item.get("text", "")
                title = item.get("title", "")
                if title and content:
                    content = f"{title}\n\n{content}"
                elif title:
                    content = title

                # Build engagement metrics (may not be available in search results)
                engagement = EngagementMetrics(
                    likes=item.get("like_count", 0) or 0,
                    shares=item.get("retweet_count", 0) or 0,
                    comments=item.get("reply_count", 0) or 0,
                    quotes=item.get("quote_count", 0) or 0,
                )

                # Extract hashtags from content
                hashtags = [
                    word[1:] for word in content.split()
                    if word.startswith("#")
                ]

                # Extract mentions from content
                mentions = [
                    word[1:] for word in content.split()
                    if word.startswith("@")
                ]

                # Author might be in 'author' or 'username'
                author = item.get("author", "") or item.get("username", "")

                post = SocialPostData(
                    post_id=item.get("id", "") or item.get("url", ""),
                    platform="twitter",
                    content=content,
                    author_id=item.get("author_id", ""),
                    author_username=author,
                    author_display_name=item.get("display_name") or author,
                    published_at=pub_date,
                    post_url=item.get("url", ""),
                    engagement=engagement,
                    hashtags=hashtags,
                    mentions=mentions,
                    media_urls=item.get("media_urls", []) or [],
                    language=item.get("language"),
                    is_repost=bool(item.get("is_retweet")),
                    raw_data=item,
                )
                posts.append(post)

            except Exception as e:
                logger.warning(f"Failed to normalize Twitter post: {e}")
                continue

        logger.info(f"Normalized {len(posts)} Twitter posts")
        return posts

    def _normalize_instagram_response(self, data) -> List[SocialPostData]:
        """Normalize Instagram API response."""
        posts = []

        # Handle both list and dict responses
        if isinstance(data, list):
            results = data
        elif isinstance(data, dict):
            results = data.get("results", []) or []
        else:
            results = []

        for item in results:
            try:
                # ForumScout may return web search format
                # Keys may include: author, date, domain, snippet, source, title, url

                # Parse publication date
                pub_date = parse_datetime(
                    item.get("timestamp", "") or item.get("date", "")
                )
                if not pub_date:
                    pub_date = datetime.now()

                # Build engagement metrics
                engagement = EngagementMetrics(
                    likes=item.get("like_count", 0) or 0,
                    comments=item.get("comment_count", 0) or 0,
                    views=item.get("view_count", 0) or 0,
                )

                # Content is in 'caption', 'snippet', or 'title'
                caption = item.get("caption", "") or item.get("snippet", "") or ""
                title = item.get("title", "")
                if title and caption:
                    caption = f"{title}\n\n{caption}"
                elif title:
                    caption = title

                # Extract hashtags from caption
                hashtags = [
                    word[1:] for word in caption.split()
                    if word.startswith("#")
                ]

                # Extract mentions
                mentions = [
                    word[1:] for word in caption.split()
                    if word.startswith("@")
                ]

                # Author might be in different keys
                author = (
                    item.get("owner_username", "") or
                    item.get("author", "") or
                    item.get("username", "")
                )

                post = SocialPostData(
                    post_id=item.get("id", "") or item.get("url", ""),
                    platform="instagram",
                    content=caption,
                    author_id=item.get("owner_id", ""),
                    author_username=author,
                    author_display_name=item.get("owner_full_name") or author,
                    published_at=pub_date,
                    post_url=item.get("url", ""),
                    engagement=engagement,
                    hashtags=hashtags,
                    mentions=mentions,
                    media_urls=[item.get("display_url")] if item.get("display_url") else [],
                    is_repost=False,
                    raw_data=item,
                )
                posts.append(post)

            except Exception as e:
                logger.warning(f"Failed to normalize Instagram post: {e}")
                continue

        logger.info(f"Normalized {len(posts)} Instagram posts")
        return posts

    def __del__(self):
        """Cleanup HTTP client on deletion."""
        if self._client is not None:
            try:
                self._client.close()
            except Exception:
                pass

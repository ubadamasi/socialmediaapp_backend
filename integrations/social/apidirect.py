"""
API Direct provider implementation.

Provides social-media listening (X / Twitter and Instagram) via API Direct
(https://apidirect.io). Replaces the legacy ForumScout integration; both
sources used the same `X-API-Key` header convention but differ on base URL,
endpoint paths, query parameters, and response shape.

The downstream `SocialListeningProviderInterface` contract is unchanged —
callers continue to receive `SocialPostData` instances regardless of which
provider is active.
"""
import logging
from datetime import datetime
from typing import List

import httpx
from django.conf import settings

from common.utils import parse_datetime
from integrations.base.provider import ProviderConfig
from integrations.base.social import (
    EngagementMetrics,
    SocialListeningProviderInterface,
    SocialPostData,
)
from integrations.exceptions import (
    APIResponseError,
    IntegrationError,
    ProviderConfigurationError,
    RateLimitError,
)

logger = logging.getLogger("sentinel.integrations.apidirect")


class ApiDirectProvider(SocialListeningProviderInterface):
    """
    API Direct implementation of SocialListeningProviderInterface.

    Uses httpx for API communication. Authentication is via the
    `X-API-Key` request header.
    """

    provider_name = "apidirect"
    BASE_URL = "https://apidirect.io"

    # API Direct's `pages` query parameter is bounded server-side at 1..10.
    _MAX_PAGES = 10

    def __init__(self, config: ProviderConfig):
        """Initialize with configuration."""
        super().__init__(config)
        self._client = None

    def _validate_config(self) -> None:
        """Validate that API key is provided."""
        if not self.config.api_key:
            raise ProviderConfigurationError(
                "API Direct API key is required",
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
        """Check API connectivity with a minimal search request."""
        try:
            self.search_twitter("test", page_size=1)
            return True
        except Exception as e:
            logger.warning(f"Health check failed: {e}")
            return False

    @classmethod
    def from_settings(cls) -> "ApiDirectProvider":
        """Create provider from Django settings."""
        api_key = getattr(settings, "APIDIRECT_API_KEY", "")
        if not api_key:
            raise ProviderConfigurationError(
                "APIDIRECT_API_KEY not configured in settings",
                provider="apidirect",
            )
        config = ProviderConfig(api_key=api_key)
        return cls(config)

    # ------------------------------------------------------------------ #
    # Search
    # ------------------------------------------------------------------ #

    def search_twitter(
        self,
        keyword: str,
        sort_by: str = "relevance",
        page: int = 1,
        page_size: int = 50,
    ) -> List[SocialPostData]:
        """
        Search Twitter / X via `GET /v1/twitter/posts`.

        The ``page`` argument from the interface is mapped to API Direct's
        ``pages`` parameter (the number of pages to fetch in a single call,
        clamped to 1-10). ``page_size`` is ignored — API Direct controls
        page size server-side. ``sort_by`` is mapped from the interface
        vocabulary to API Direct's (``most_recent`` / ``relevance``).
        """
        sort_map = {
            "relevance": "relevance",
            "recent": "most_recent",
            "popular": "relevance",
        }
        api_sort = sort_map.get((sort_by or "").lower(), "most_recent")

        params = {
            "query": keyword,
            "pages": self._clamp_pages(page),
            "sort_by": api_sort,
        }

        try:
            client = self._get_client()
            logger.info(f"Searching Twitter with keyword: {keyword}")
            response = client.get(f"{self.BASE_URL}/v1/twitter/posts", params=params)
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
        """
        Search Instagram via `GET /v1/instagram/posts`.

        API Direct's Instagram endpoint does not accept a sort parameter —
        ``sort_by`` is accepted here for interface compatibility but
        silently ignored. ``page`` is mapped to ``pages`` (1-10);
        ``page_size`` is ignored.
        """
        params = {
            "query": keyword,
            "pages": self._clamp_pages(page),
        }

        try:
            client = self._get_client()
            logger.info(f"Searching Instagram with keyword: {keyword}")
            response = client.get(f"{self.BASE_URL}/v1/instagram/posts", params=params)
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

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #

    @classmethod
    def _clamp_pages(cls, value: int) -> int:
        """Clamp the requested page count to API Direct's 1..10 range."""
        try:
            n = int(value or 1)
        except (TypeError, ValueError):
            n = 1
        return max(1, min(cls._MAX_PAGES, n))

    def _handle_response_errors(self, response: httpx.Response) -> None:
        """Translate HTTP errors into our integration exceptions."""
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

    @staticmethod
    def _extract_posts(data) -> list:
        """Return the ``posts`` array from a response payload, defensively."""
        if isinstance(data, dict):
            posts = data.get("posts")
            if isinstance(posts, list):
                return posts
            # Backwards-compatible fallbacks if a future variant uses a
            # different envelope; safe to keep since they cost nothing.
            results = data.get("results")
            if isinstance(results, list):
                return results
        if isinstance(data, list):
            return data
        return []

    @staticmethod
    def _content_with_title(title: str, body: str) -> str:
        """Prepend a non-empty title to the body, matching prior behaviour."""
        title = (title or "").strip()
        body = (body or "").strip()
        if title and body:
            return f"{title}\n\n{body}"
        return title or body

    @staticmethod
    def _hashtags_from(text: str) -> list[str]:
        """Fallback hashtag extraction when the server array is missing."""
        return [word[1:] for word in (text or "").split() if word.startswith("#")]

    @staticmethod
    def _mentions_from(text: str) -> list[str]:
        """Fallback mention extraction when the server array is missing."""
        return [word[1:] for word in (text or "").split() if word.startswith("@")]

    # ------------------------------------------------------------------ #
    # Normalisation
    # ------------------------------------------------------------------ #

    def _normalize_twitter_response(self, data) -> List[SocialPostData]:
        """Normalize API Direct's Twitter response into SocialPostData."""
        posts: list[SocialPostData] = []

        for item in self._extract_posts(data):
            try:
                pub_date = parse_datetime(item.get("date", "")) or datetime.now()

                snippet = item.get("snippet", "") or ""
                title = item.get("title", "") or ""
                content = self._content_with_title(title, snippet)

                engagement = EngagementMetrics(
                    likes=item.get("likes", 0) or 0,
                    shares=item.get("retweets", 0) or 0,
                    comments=item.get("replies", 0) or 0,
                    quotes=item.get("quotes", 0) or 0,
                    views=item.get("views", 0) or 0,
                )

                hashtags = item.get("hashtags") or self._hashtags_from(content)
                mentions = item.get("user_mentions") or self._mentions_from(content)

                author = item.get("author", "") or ""
                post_url = item.get("url", "") or ""

                is_reply = bool(item.get("is_reply"))
                is_quote = bool(item.get("is_quote"))

                post = SocialPostData(
                    post_id=post_url,  # API Direct has no stable post id
                    platform="twitter",
                    content=content,
                    author_id="",
                    author_username=author,
                    author_display_name=author,
                    published_at=pub_date,
                    post_url=post_url,
                    engagement=engagement,
                    hashtags=list(hashtags),
                    mentions=list(mentions),
                    media_urls=[],
                    language=item.get("lang"),
                    is_repost=is_reply or is_quote,
                    raw_data=item,
                )
                posts.append(post)

            except Exception as e:
                logger.warning(f"Failed to normalize Twitter post: {e}")
                continue

        logger.info(f"Normalized {len(posts)} Twitter posts")
        return posts

    def _normalize_instagram_response(self, data) -> List[SocialPostData]:
        """Normalize API Direct's Instagram response into SocialPostData."""
        posts: list[SocialPostData] = []

        for item in self._extract_posts(data):
            try:
                pub_date = parse_datetime(item.get("date", "")) or datetime.now()

                snippet = item.get("snippet", "") or ""
                title = item.get("title", "") or ""
                content = self._content_with_title(title, snippet)

                engagement = EngagementMetrics(
                    likes=item.get("likes", 0) or 0,
                    shares=item.get("shares", 0) or 0,
                    comments=item.get("comments", 0) or 0,
                    views=item.get("views", 0) or 0,
                )

                hashtags = item.get("hashtags") or self._hashtags_from(content)
                mentions = item.get("mentions") or self._mentions_from(content)

                author = item.get("author", "") or ""
                author_display = item.get("author_name") or author
                post_url = item.get("url", "") or ""

                post = SocialPostData(
                    post_id=post_url,
                    platform="instagram",
                    content=content,
                    author_id="",
                    author_username=author,
                    author_display_name=author_display,
                    published_at=pub_date,
                    post_url=post_url,
                    engagement=engagement,
                    hashtags=list(hashtags),
                    mentions=list(mentions),
                    media_urls=[],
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

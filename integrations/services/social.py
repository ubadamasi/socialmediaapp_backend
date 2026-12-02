"""Social search through the BeeSoft Social API: POST /v1/social/search."""
from typing import Any, List

from integrations.base.social import EngagementMetrics, SocialListeningProviderInterface, SocialPostData
from integrations.client import ApiResult

from .common import (
    count, items, not_sent, optional_text, parse_timestamp, raw_data, string_list, text, url, usable_id,
)

PLATFORMS = ("twitter", "instagram")
SORTS = ("relevance", "recent", "popular")
DEFAULT_SORT = "recent"  # for an unknown sort order, as before
MIN_PAGES, MAX_PAGES = 1, 10


def clamp_pages(value: Any) -> int:
    """A page count within the service's 1..10."""
    try:
        pages = int(value)
    except (TypeError, ValueError):
        pages = MIN_PAGES
    return max(MIN_PAGES, min(MAX_PAGES, pages))


class SocialService(SocialListeningProviderInterface):
    """
    SocialListeningProviderInterface over the BeeSoft Social API. `page` is the number of pages to fetch (1-10);
    `page_size` is ignored (the service decides the page size).
    """

    capability = "social"

    def search_twitter(
        self,
        keyword: str,
        sort_by: str = "relevance",
        page: int = 1,
        page_size: int = 50,
    ) -> List[SocialPostData]:
        return self._search("twitter", keyword, sort_by, page)

    def search_instagram(
        self,
        keyword: str,
        sort_by: str = "relevance",
        page: int = 1,
        page_size: int = 50,
    ) -> List[SocialPostData]:
        """Instagram search (the service ignores the sort order)."""
        return self._search("instagram", keyword, sort_by, page)

    def _search(self, platform: str, keyword: str, sort_by: str, page: int) -> List[SocialPostData]:
        query = str(keyword or "").strip()
        if not query:
            raise not_sent(self.capability, "the query is empty")
        sort = str(sort_by or "").strip().lower()
        body = {
            "platform": platform,
            "query": query,
            "sort": sort if sort in SORTS else DEFAULT_SORT,
            "pages": clamp_pages(page),
        }
        return self._posts(self.client.post("/v1/social/search", body, capability=self.capability), platform)

    def _posts(self, result: ApiResult, platform: str) -> List[SocialPostData]:
        retrieved_at = parse_timestamp(result.data.get("retrieved_at"))
        posts = []
        for item in items(result.data, "items", result.request_id, self.capability):
            post_id = usable_id(item.get("post_id"), "social post")
            if post_id is None:
                continue
            engagement = item.get("engagement") if isinstance(item.get("engagement"), dict) else {}
            posts.append(SocialPostData(
                post_id=post_id,
                platform=item.get("platform") if item.get("platform") in PLATFORMS else platform,
                content=text(item.get("content")),
                author_id=text(item.get("author_id"), 255),
                author_username=text(item.get("author_username"), 255),
                published_at=parse_timestamp(item.get("published_at"), retrieved_at),
                post_url=url(item.get("post_url")),
                author_display_name=text(item.get("author_display_name"), 255),
                engagement=EngagementMetrics(
                    likes=count(engagement.get("likes")),
                    shares=count(engagement.get("shares")),
                    comments=count(engagement.get("comments")),
                    views=count(engagement.get("views")),
                    quotes=count(engagement.get("quotes")),
                ),
                hashtags=string_list(item.get("hashtags")),
                mentions=string_list(item.get("mentions")),
                media_urls=string_list(item.get("media_urls")),
                language=optional_text(item.get("language")),
                is_repost=item.get("is_repost") is True,
                raw_data=raw_data(result.request_id),
            ))
        return posts

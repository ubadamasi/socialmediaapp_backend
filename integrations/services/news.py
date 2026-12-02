"""News through the BeeSoft Social API: POST /v1/news/latest and /v1/news/search."""
import logging
import re
from datetime import datetime
from typing import Any, List, Optional

from integrations.base.news import NewsArticleData, NewsProviderInterface
from integrations.client import ApiResult

from .common import items, not_sent, parse_timestamp, raw_data, string_list, text, url, usable_id

logger = logging.getLogger("sentinel.integrations.social_api")

# The neutral news categories (the console offers exactly these).
NEWS_CATEGORIES = ("politics", "economy", "security", "social", "technology", "sports", "entertainment", "other")
# Category values stored by earlier versions of Sentinel, and the neutral category each one now means.
LEGACY_CATEGORIES = {
    "business": "economy",
    "crime": "security",
    "top": "other",
    "world": "other",
    "domestic": "other",
    "lifestyle": "social",
    "health": "social",
    "education": "social",
    "environment": "social",
    "food": "social",
    "tourism": "social",
    "science": "technology",
}
DEFAULT_COUNTRY = "ng"
MIN_LIMIT, MAX_LIMIT = 1, 100  # the contract's bounds on limit
# Sentinel asks for at most this many articles per request, as it did before the move to the service: one page of the
# service's news provider. The service fetches a larger limit page by page (10 articles each) and every page is billed
# to the account all of the service's clients share, while its per-client quotas count requests, not pages.
MAX_ARTICLES_PER_REQUEST = 10
# The contract's bounds on news/latest keywords and the news/search query.
MAX_KEYWORDS, MAX_KEYWORD_CHARS = 10, 100
MAX_QUERY_CHARS = 512
_COUNTRY_RE = re.compile(r"[a-z]{2}")


def normalise_category(value: Any) -> Optional[str]:
    """The neutral category for a value (neutral or legacy, any case); None when empty or unknown."""
    category = str(value or "").strip().lower()
    if category in NEWS_CATEGORIES:
        return category
    return LEGACY_CATEGORIES.get(category)


def normalise_country(value: Any, default: Optional[str] = DEFAULT_COUNTRY) -> Optional[str]:
    """A lower-case ISO 3166-1 alpha-2 code; empty gives `default`. Raises when it is not a two-letter code."""
    country = str(value or "").strip().lower()
    if not country:
        return default
    if not _COUNTRY_RE.fullmatch(country):
        raise not_sent("news", "the country must be a two-letter code")
    return country


def clamp_limit(value: Any, default: int = 50) -> int:
    """A limit within the service's 1..100."""
    try:
        limit = int(value)
    except (TypeError, ValueError):
        limit = default
    return max(MIN_LIMIT, min(MAX_LIMIT, limit))


class NewsService(NewsProviderInterface):
    """NewsProviderInterface over the BeeSoft Social API. Each request asks for at most MAX_ARTICLES_PER_REQUEST."""

    capability = "news"

    def fetch_latest(
        self,
        country: str = DEFAULT_COUNTRY,
        category: Optional[str] = None,
        keywords: Optional[List[str]] = None,
        page_size: int = 50,
    ) -> List[NewsArticleData]:
        """
        Latest news for a country (empty: Nigeria), optionally one category and keywords (any of them; the first
        MAX_KEYWORDS distinct ones are sent, and one longer than MAX_KEYWORD_CHARS is refused).
        """
        body = {"country": normalise_country(country), "limit": min(clamp_limit(page_size), MAX_ARTICLES_PER_REQUEST)}
        if category:
            body["category"] = self._category(category)
        terms = list(dict.fromkeys(str(k).strip() for k in keywords or [] if str(k or "").strip()))
        if any(len(term) > MAX_KEYWORD_CHARS for term in terms):
            raise not_sent(self.capability, f"a keyword is longer than {MAX_KEYWORD_CHARS} characters")
        if len(terms) > MAX_KEYWORDS:
            logger.warning("news/latest: %d keywords given, the first %d sent", len(terms), MAX_KEYWORDS)
            terms = terms[:MAX_KEYWORDS]
        if terms:
            body["keywords"] = terms
        return self._articles(self.client.post("/v1/news/latest", body, capability=self.capability))

    def fetch_by_query(
        self,
        query: str,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        page_size: int = 50,
        *,
        country: Optional[str] = None,
        category: Optional[str] = None,
    ) -> List[NewsArticleData]:
        """News matching a query, from any country unless one is given. The service has no date range."""
        if from_date is not None or to_date is not None:
            raise not_sent(self.capability, "the news search takes no date range")
        query = str(query or "").strip()
        if not query:
            raise not_sent(self.capability, "the query is empty")
        if len(query) > MAX_QUERY_CHARS:
            raise not_sent(self.capability, f"the query is longer than {MAX_QUERY_CHARS} characters")
        body = {"query": query, "limit": min(clamp_limit(page_size), MAX_ARTICLES_PER_REQUEST)}
        country = normalise_country(country, default=None)
        if country:
            body["country"] = country
        if category:
            body["category"] = self._category(category)
        return self._articles(self.client.post("/v1/news/search", body, capability=self.capability))

    def _category(self, value: Any) -> str:
        category = normalise_category(value)
        if category is None:
            raise not_sent(self.capability, "unknown news category")
        return category

    def _articles(self, result: ApiResult) -> List[NewsArticleData]:
        retrieved_at = parse_timestamp(result.data.get("retrieved_at"))
        articles = []
        for item in items(result.data, "items", result.request_id, self.capability):
            article_id = usable_id(item.get("article_id"), "news article")
            if article_id is None:
                continue
            articles.append(NewsArticleData(
                article_id=article_id,
                title=text(item.get("title"), 500),
                source_name=text(item.get("source_name"), 255),
                source_url=url(item.get("source_url")),
                published_at=parse_timestamp(item.get("published_at"), retrieved_at),
                description=text(item.get("description")),
                content=text(item.get("content")),
                category=text(item.get("category"), 100),
                keywords=string_list(item.get("keywords")),
                image_url=url(item.get("image_url")),
                language=item.get("language") or "en",
                country=item.get("country") or DEFAULT_COUNTRY,
                raw_data=raw_data(result.request_id),
            ))
        return articles

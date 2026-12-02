"""
News ingestion task.

Fetches news articles through the BeeSoft Social API (integrations) and stores them in the database.
"""
import logging
from typing import TYPE_CHECKING

from django.db import transaction

from common.exceptions import IntegrationError
from integrations.registry import ProviderRegistry
from listening.models import NewsArticle

if TYPE_CHECKING:
    from flows.engine.base import FlowContext

logger = logging.getLogger(__name__)


def execute_step(context: "FlowContext") -> "FlowContext":
    """
    Execute news ingestion step.

    Fetches news articles based on configuration and stores them.

    Args:
        context: Flow context with configuration

    Returns:
        Updated context with fetched articles
    """
    from listening.models import ListeningSession

    logger.info(f"Starting news ingestion for session {context.listening_session_id}")

    config = context.config or {}
    categories = config.get("news_categories", [])
    keywords = config.get("news_keywords", [])
    country = config.get("country") or "ng"  # Default to Nigeria (the news service lower-cases it)
    max_articles = config.get("max_news_articles", 50)

    # Get the news service
    try:
        registry = ProviderRegistry()
        news_provider = registry.get_news_provider()
    except Exception as e:
        logger.error(f"Failed to get the news service: {e}")
        raise IntegrationError(
            f"Failed to initialize the news service: {e}",
            provider="news",
            original_error=e,
        )

    articles_data = []

    # Fetch by categories if provided
    if categories:
        for category in categories:
            try:
                logger.info(f"Fetching news for category: {category}")
                fetched = news_provider.fetch_latest(
                    country=country,
                    category=category,
                    page_size=max_articles // len(categories) if categories else max_articles,
                )
                articles_data.extend(fetched)
            except Exception as e:
                logger.warning(f"Failed to fetch news for category {category}: {e}")
                context.add_error("news_ingestion", f"Failed for category {category}: {e}")

    # Fetch by keywords if provided
    if keywords:
        for keyword in keywords:
            try:
                logger.info(f"Fetching news for keyword: {keyword}")
                fetched = news_provider.fetch_by_query(
                    query=keyword,
                    page_size=max_articles // len(keywords) if keywords else max_articles,
                )
                articles_data.extend(fetched)
            except Exception as e:
                logger.warning(f"Failed to fetch news for keyword {keyword}: {e}")
                context.add_error("news_ingestion", f"Failed for keyword {keyword}: {e}")

    # If no specific config, fetch general latest news
    if not categories and not keywords:
        try:
            logger.info("Fetching general latest news")
            articles_data = news_provider.fetch_latest(
                country=country,
                page_size=max_articles,
            )
        except Exception as e:
            logger.error(f"Failed to fetch latest news: {e}")
            context.add_error("news_ingestion", f"Failed to fetch latest news: {e}")
            # Don't raise - allow flow to continue with empty articles
            # This enables manual keyword-based social listening

    # If all fetches failed and we have no articles, log warning but continue
    if not articles_data:
        logger.warning("No news articles fetched - flow will continue with manual keywords if available")

    # Deduplicate by article_id
    seen_ids = set()
    unique_articles = []
    for article in articles_data:
        article_id = article.article_id
        if article_id not in seen_ids:
            seen_ids.add(article_id)
            unique_articles.append(article)

    logger.info(f"Fetched {len(unique_articles)} unique articles")

    # Store articles in database
    session = ListeningSession.objects.get(id=context.listening_session_id)

    with transaction.atomic():
        created_count = 0
        for article_data in unique_articles:
            # Check if article already exists
            if NewsArticle.objects.filter(article_id=article_data.article_id).exists():
                continue

            NewsArticle.objects.create(
                article_id=article_data.article_id,
                title=article_data.title or "",
                description=article_data.description or "",
                content=article_data.content or "",
                source_name=article_data.source_name or "",
                source_url=article_data.source_url or "",
                published_at=article_data.published_at,
                category=article_data.category or "",
                keywords=article_data.keywords or [],
                image_url=article_data.image_url or "",
                listening_session=session,
                raw_data=article_data.raw_data or {},
            )
            created_count += 1

    logger.info(f"Created {created_count} new articles in database")

    # Update context with article data for next steps
    context.news_articles = [
        {
            "article_id": a.article_id,
            "title": a.title,
            "description": a.description or "",
            "content": a.content or "",
            "source_name": a.source_name,
            "keywords": a.keywords,
        }
        for a in unique_articles
    ]

    return context

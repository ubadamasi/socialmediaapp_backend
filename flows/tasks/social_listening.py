"""
Social listening task.

Searches social media platforms using signals or admin-provided keywords.
"""
import logging
from typing import TYPE_CHECKING

from django.db import transaction

from common.exceptions import IntegrationError
from core.enums import Platform, SignalSource, SignalStatus
from integrations.registry import ProviderRegistry
from listening.models import AuthorSuppression, SocialPost
from signals.models import Signal

if TYPE_CHECKING:
    from flows.engine.base import FlowContext

logger = logging.getLogger(__name__)


def execute_step(context: "FlowContext") -> "FlowContext":
    """
    Execute social listening step.

    Searches social media platforms using discovered signals or admin keywords.

    Args:
        context: Flow context with signals/keywords configuration

    Returns:
        Updated context with collected social posts
    """
    from listening.models import ListeningSession

    logger.info(f"Starting social listening for session {context.listening_session_id}")

    # Determine keywords to search
    keywords_to_search = []
    signals_map = {}  # Map keyword to signal for linking posts

    # First, check for discovered signals (from autonomous flow)
    if context.discovered_signals:
        for signal_data in context.discovered_signals:
            keyword = signal_data.get("keyword")
            if keyword:
                keywords_to_search.append(keyword)
                signals_map[keyword.lower()] = signal_data.get("id")

    # Then check for admin-provided keywords/hashtags (directed flow)
    config = context.config or {}
    admin_keywords = config.get("keywords", [])
    admin_hashtags = config.get("hashtags", [])

    session = ListeningSession.objects.get(id=context.listening_session_id)

    # Create signals for admin-provided keywords
    with transaction.atomic():
        for keyword in admin_keywords:
            if keyword and keyword.lower() not in [k.lower() for k in keywords_to_search]:
                keywords_to_search.append(keyword)
                # Create signal if it doesn't exist
                signal, created = Signal.objects.get_or_create(
                    keyword=keyword,
                    listening_session=session,
                    defaults={
                        "source": SignalSource.MANUAL.value,
                        "status": SignalStatus.ACTIVE.value,
                    }
                )
                signals_map[keyword.lower()] = str(signal.id)

        for hashtag in admin_hashtags:
            clean_hashtag = hashtag.lstrip("#")
            if clean_hashtag and clean_hashtag.lower() not in [k.lower() for k in keywords_to_search]:
                keywords_to_search.append(clean_hashtag)
                signal, created = Signal.objects.get_or_create(
                    keyword=clean_hashtag,
                    hashtag=clean_hashtag,
                    listening_session=session,
                    defaults={
                        "source": SignalSource.MANUAL.value,
                        "status": SignalStatus.ACTIVE.value,
                    }
                )
                signals_map[clean_hashtag.lower()] = str(signal.id)

    if not keywords_to_search:
        logger.warning("No keywords available for social listening")
        return context

    logger.info(f"Searching for {len(keywords_to_search)} keywords")

    # Get the social search service
    try:
        registry = ProviderRegistry()
        social_provider = registry.get_social_provider()
    except Exception as e:
        logger.error(f"Failed to get the social search service: {e}")
        raise IntegrationError(
            f"Failed to initialize the social search service: {e}",
            provider="social",
            original_error=e,
        )

    # Configuration
    platforms = config.get("platforms", ["twitter", "instagram"])
    max_posts_per_keyword = config.get("max_posts_per_keyword", 100)

    all_posts = []

    for keyword in keywords_to_search:
        signal_id = signals_map.get(keyword.lower())

        # Search Twitter
        if "twitter" in platforms:
            try:
                logger.info(f"Searching Twitter for: {keyword}")
                twitter_posts = social_provider.search_twitter(
                    keyword=keyword,
                    page_size=max_posts_per_keyword,
                )
                for post in twitter_posts:
                    post.signal_id = signal_id
                all_posts.extend(twitter_posts)
            except Exception as e:
                logger.warning(f"Twitter search failed for {keyword}: {e}")
                context.add_error("social_listening", f"Twitter search failed for {keyword}: {e}")

        # Search Instagram
        if "instagram" in platforms:
            try:
                logger.info(f"Searching Instagram for: {keyword}")
                instagram_posts = social_provider.search_instagram(
                    keyword=keyword,
                    page_size=max_posts_per_keyword,
                )
                for post in instagram_posts:
                    post.signal_id = signal_id
                all_posts.extend(instagram_posts)
            except Exception as e:
                logger.warning(f"Instagram search failed for {keyword}: {e}")
                context.add_error("social_listening", f"Instagram search failed for {keyword}: {e}")

    logger.info(f"Collected {len(all_posts)} social posts")

    # Deduplicate by post_id + platform
    seen_keys = set()
    unique_posts = []
    for post in all_posts:
        key = (post.post_id, post.platform)
        if key not in seen_keys:
            seen_keys.add(key)
            unique_posts.append(post)

    logger.info(f"Unique posts after deduplication: {len(unique_posts)}")

    # Snapshot active watchlists once for keyword flagging across all posts in this step
    from alerts.services import active_watchlist_snapshot, flag_post_with_keywords
    watchlists = active_watchlist_snapshot()

    # Authors who objected or whose data was erased (NDPA): their posts are never stored.
    suppressed = AuthorSuppression.suppressed_set()
    suppressed_count = 0

    # Store posts in database
    created_count = 0
    for post_data in unique_posts:
        post_id = post_data.post_id or ""
        platform = post_data.platform or ""

        # Skip posts with no usable identifier
        if not post_id:
            logger.debug("Skipping post with empty post_id")
            continue

        if suppressed and (platform, AuthorSuppression.normalise(post_data.author_username)) in suppressed:
            suppressed_count += 1
            continue

        # Check existence first — avoids IntegrityError which poisons
        # SQLite's transaction state inside atomic blocks.
        if SocialPost.objects.filter(
            post_id=post_id,
            platform=platform,
            listening_session=session,
        ).exists():
            logger.debug(f"Skipping existing post: {post_id}")
            continue

        # Get signal if available
        signal = None
        if hasattr(post_data, 'signal_id') and post_data.signal_id:
            try:
                signal = Signal.objects.get(id=post_data.signal_id)
            except Signal.DoesNotExist:
                pass

        post = SocialPost.objects.create(
            post_id=post_id,
            platform=platform,
            content=post_data.content or "",
            author_id=post_data.author_id or "",
            author_username=post_data.author_username or "",
            author_display_name=post_data.author_display_name or "",
            published_at=post_data.published_at,
            post_url=post_data.post_url or "",
            engagement=post_data.engagement.to_dict() if post_data.engagement else {},
            hashtags=post_data.hashtags or [],
            mentions=post_data.mentions or [],
            listening_session=session,
            signal=signal,
            raw_data=post_data.raw_data or {},
        )
        created_count += 1

        # Run keyword/regex watchlist matching against the freshly stored
        # post. Failures here must not poison the ingestion loop.
        if watchlists:
            try:
                flag_post_with_keywords(post, watchlists=watchlists)
            except Exception as exc:
                logger.warning(
                    "Keyword flagging failed for post %s: %s", post.pk, exc,
                )

    logger.info(f"Created {created_count} new social posts in database")
    if suppressed_count:
        logger.info(f"Skipped {suppressed_count} post(s) by suppressed authors")

    # Update context: what the later steps (narrative analysis) see. Suppressed authors' posts are left out here too,
    # so their text never reaches the AI service either.
    context.social_posts = [
        {
            "post_id": p.post_id,
            "platform": p.platform,
            "content": p.content,
            "author_username": p.author_username,
        }
        for p in unique_posts
        if not (suppressed and (p.platform or "", AuthorSuppression.normalise(p.author_username)) in suppressed)
    ]

    # Mark signals as processed
    processed_signal_ids = set(signals_map.values())
    Signal.objects.filter(id__in=processed_signal_ids).update(
        status=SignalStatus.PROCESSED.value
    )

    return context

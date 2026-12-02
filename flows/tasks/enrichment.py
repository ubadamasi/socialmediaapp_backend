"""
Enrichment task.

Performs deep scraping of profiles and threads for additional context.
"""
import logging
from typing import TYPE_CHECKING

from django.conf import settings
from django.db import transaction

from common.exceptions import IntegrationError
from core.enums import EnrichmentType, Platform
from integrations.registry import ProviderRegistry
from enrichment.models import EnrichmentResult

if TYPE_CHECKING:
    from flows.engine.base import FlowContext

logger = logging.getLogger(__name__)


def execute_step(context: "FlowContext") -> "FlowContext":
    """
    Execute enrichment step.

    Scrapes profiles of influential users and threads for additional context.

    Args:
        context: Flow context with social posts

    Returns:
        Updated context with enrichment results
    """
    from listening.models import ListeningSession, SocialPost

    logger.info(f"Starting enrichment for session {context.listening_session_id}")

    config = context.config or {}
    enable_enrichment = config.get("enable_enrichment", True)

    # Profiling of individual authors (follower counts, profiles, threads) is high-risk processing under the NDPA: it
    # stays off platform-wide until the DPIA approves it (ENRICHMENT_ENABLED), whatever a flow's configuration asks.
    if not getattr(settings, "ENRICHMENT_ENABLED", False):
        logger.info("Enrichment is switched off platform-wide (ENRICHMENT_ENABLED); step skipped")
        return context

    if not enable_enrichment:
        logger.info("Enrichment disabled in configuration")
        return context

    # Check if we have posts to enrich
    if not context.social_posts:
        logger.warning("No social posts available for enrichment")
        return context

    # Get the scraping service
    try:
        registry = ProviderRegistry()
        scraping_provider = registry.get_scraping_provider()
    except Exception as e:
        logger.warning(f"Failed to get the scraping service: {e}")
        # Enrichment is optional, so we just return
        context.add_error("enrichment", f"Scraping service unavailable: {e}")
        return context

    # Get listening session
    session = ListeningSession.objects.get(id=context.listening_session_id)

    # Configuration
    max_profiles = config.get("max_profile_enrichments", 5)
    max_threads = config.get("max_thread_enrichments", 3)

    enrichment_results = []

    # Identify influential users for profile scraping
    # Get posts from the session and identify unique authors with high engagement
    session_posts = SocialPost.objects.filter(
        listening_session=session
    ).order_by('-published_at')[:100]

    # Track which profiles we've scraped
    scraped_profiles = set()
    profile_count = 0

    for post in session_posts:
        if profile_count >= max_profiles:
            break

        # Calculate engagement score
        engagement = post.engagement or {}
        engagement_score = sum(engagement.values()) if engagement else 0

        # Only scrape profiles with significant engagement
        if engagement_score < 100:
            continue

        profile_key = (post.platform, post.author_username)
        if profile_key in scraped_profiles:
            continue

        scraped_profiles.add(profile_key)

        try:
            logger.info(f"Scraping profile: {post.author_username} on {post.platform}")

            profile_data = scraping_provider.scrape_profile(
                platform=post.platform,
                username=post.author_username,
            )

            if profile_data:
                with transaction.atomic():
                    enrichment = EnrichmentResult.objects.create(
                        enrichment_type=EnrichmentType.PROFILE.value,
                        platform=post.platform,
                        target_identifier=post.author_username,
                        profile_data=profile_data.to_dict(),
                        follower_count=profile_data.follower_count,
                        following_count=profile_data.following_count,
                        is_verified=profile_data.is_verified,
                        influence_score=_calculate_influence_score(profile_data),
                        raw_result=profile_data.raw_data,
                        listening_session=session,
                        social_post=post,
                    )
                    enrichment_results.append(enrichment)
                    profile_count += 1

        except Exception as e:
            logger.warning(f"Profile scraping failed for {post.author_username}: {e}")
            context.add_error("enrichment", f"Profile scrape failed: {post.author_username}")

    logger.info(f"Scraped {profile_count} profiles")

    # Thread enrichment for posts with high engagement
    thread_count = 0
    for post in session_posts:
        if thread_count >= max_threads:
            break

        engagement = post.engagement or {}
        reply_count = engagement.get("replies", engagement.get("comments", 0))

        # Only scrape threads with significant discussion
        if reply_count < 10:
            continue

        try:
            logger.info(f"Scraping thread: {post.post_url}")

            thread_data = scraping_provider.scrape_thread(
                platform=post.platform,
                post_url=post.post_url,
            )

            if thread_data:
                with transaction.atomic():
                    enrichment = EnrichmentResult.objects.create(
                        enrichment_type=EnrichmentType.THREAD.value,
                        platform=post.platform,
                        target_identifier=post.post_url,
                        thread_data=thread_data.to_dict(),
                        reply_count=thread_data.total_replies,
                        participant_count=len(thread_data.participants),
                        raw_result=thread_data.raw_data,
                        listening_session=session,
                        social_post=post,
                    )
                    enrichment_results.append(enrichment)
                    thread_count += 1

        except Exception as e:
            logger.warning(f"Thread scraping failed for {post.post_url}: {e}")
            context.add_error("enrichment", f"Thread scrape failed: {post.post_id}")

    logger.info(f"Scraped {thread_count} threads")

    # Update context
    context.enrichment_results = [
        {
            "id": str(e.id),
            "type": e.enrichment_type,
            "target": e.target_identifier,
            "platform": e.platform,
        }
        for e in enrichment_results
    ]

    return context


def _calculate_influence_score(profile_data) -> float:
    """
    Calculate an influence score based on profile metrics.

    Returns a score between 0 and 1.
    """
    followers = profile_data.follower_count or 0
    following = profile_data.following_count or 1
    is_verified = profile_data.is_verified

    # Follower/following ratio (capped at 10)
    ratio = min(followers / following, 10) if following > 0 else 0

    # Logarithmic follower score (normalized to 0-1 range)
    import math
    follower_score = min(math.log10(followers + 1) / 7, 1.0)  # 10M followers = 1.0

    # Combine factors
    base_score = (follower_score * 0.6) + (ratio / 10 * 0.3)

    # Verification bonus
    if is_verified:
        base_score = min(base_score + 0.1, 1.0)

    return round(base_score, 3)

"""
Async tasks for the signals app.

Provides Django-Q2 task functions for signal enrichment.
"""
import logging

from django.conf import settings
from django.db import transaction

from core.enums import EnrichmentType
from integrations.registry import ProviderRegistry

logger = logging.getLogger("sentinel.signals.tasks")


def enrich_signal_posts(signal_id: str, config: dict) -> dict:
    """
    Enrich posts associated with a signal by scraping profiles and threads.

    This is the entry point for Django-Q2 async task execution,
    referenced as "signals.tasks.enrich_signal_posts".

    Args:
        signal_id: UUID of the Signal record
        config: Enrichment configuration with keys:
            - max_profiles (int): Maximum profiles to scrape
            - max_threads (int): Maximum threads to scrape
            - platforms (list[str]): Platforms to enrich

    Returns:
        Dictionary with enrichment summary
    """
    from signals.models import Signal
    from listening.models import SocialPost
    from enrichment.models import EnrichmentResult

    # Checked again here: a task queued before the switch was turned off must not run.
    if not getattr(settings, "ENRICHMENT_ENABLED", False):
        logger.info("Enrichment for signal %s skipped: switched off platform-wide (ENRICHMENT_ENABLED)", signal_id)
        return {"signal_id": signal_id, "skipped": "enrichment_disabled"}

    logger.info(f"Starting enrichment for signal {signal_id}")

    try:
        signal = Signal.objects.get(id=signal_id)
    except Signal.DoesNotExist:
        logger.error(f"Signal not found: {signal_id}")
        return {"error": f"Signal {signal_id} not found"}

    # Get the scraping service
    try:
        registry = ProviderRegistry()
        scraping_provider = registry.get_scraping_provider()
    except Exception as e:
        logger.error(f"Failed to get the scraping service: {e}")
        return {"error": f"Scraping service unavailable: {e}"}

    # Configuration
    max_profiles = config.get("max_profiles", 10)
    max_threads = config.get("max_threads", 5)
    platforms = config.get("platforms", ["twitter", "instagram"])

    # Get posts for this signal
    posts = signal.social_posts.filter(
        platform__in=platforms
    ).select_related("listening_session").order_by("-published_at")

    if not posts.exists():
        logger.warning(f"No posts to enrich for signal {signal_id}")
        return {"message": "No posts available for enrichment"}

    enriched_profiles = 0
    enriched_threads = 0
    errors = []
    scraped_usernames = set()

    # --- Profile enrichment ---
    for post in posts:
        if enriched_profiles >= max_profiles:
            break

        # Skip already scraped usernames
        profile_key = (post.platform, post.author_username)
        if profile_key in scraped_usernames:
            continue
        scraped_usernames.add(profile_key)

        try:
            logger.info(f"Scraping profile: {post.author_username} on {post.platform}")
            profile_data = scraping_provider.scrape_profile(
                platform=post.platform,
                username=post.author_username,
            )

            if profile_data:
                with transaction.atomic():
                    EnrichmentResult.objects.create(
                        enrichment_type=EnrichmentType.PROFILE.value,
                        platform=post.platform,
                        target_identifier=post.author_username,
                        profile_data=profile_data.to_dict(),
                        follower_count=profile_data.follower_count,
                        following_count=profile_data.following_count,
                        is_verified=profile_data.is_verified,
                        influence_score=_calculate_influence_score(profile_data),
                        raw_result=profile_data.raw_data,
                        listening_session=post.listening_session,
                        social_post=post,
                    )
                    enriched_profiles += 1

        except Exception as e:
            logger.warning(f"Profile scraping failed for {post.author_username}: {e}")
            errors.append(f"Profile scrape failed: {post.author_username}: {e}")

    # --- Thread enrichment ---
    for post in posts:
        if enriched_threads >= max_threads:
            break

        # Only scrape threads with significant discussion
        engagement = post.engagement or {}
        reply_count = engagement.get("replies", engagement.get("comments", 0)) or 0
        if reply_count < 5:
            continue

        try:
            logger.info(f"Scraping thread: {post.post_url}")
            thread_data = scraping_provider.scrape_thread(
                platform=post.platform,
                post_url=post.post_url,
            )

            if thread_data:
                with transaction.atomic():
                    EnrichmentResult.objects.create(
                        enrichment_type=EnrichmentType.THREAD.value,
                        platform=post.platform,
                        target_identifier=post.post_url,
                        thread_data=thread_data.to_dict(),
                        reply_count=thread_data.total_replies,
                        participant_count=len(thread_data.participants),
                        raw_result=thread_data.raw_data,
                        listening_session=post.listening_session,
                        social_post=post,
                    )
                    enriched_threads += 1

        except Exception as e:
            logger.warning(f"Thread scraping failed for {post.post_url}: {e}")
            errors.append(f"Thread scrape failed: {post.post_id}: {e}")

    summary = {
        "status": "completed",
        "signal_id": signal_id,
        "enriched_profiles": enriched_profiles,
        "enriched_threads": enriched_threads,
        "errors": errors,
    }

    logger.info(
        f"Enrichment complete for signal {signal_id}: "
        f"{enriched_profiles} profiles, {enriched_threads} threads"
    )

    return summary


def _calculate_influence_score(profile_data) -> float:
    """
    Calculate an influence score based on profile metrics.

    Returns a score between 0 and 1.
    """
    import math

    followers = profile_data.follower_count or 0
    following = profile_data.following_count or 1

    # Follower/following ratio (capped at 10)
    ratio = min(followers / following, 10) if following > 0 else 0

    # Logarithmic follower score (normalized to 0-1 range)
    follower_score = min(math.log10(followers + 1) / 7, 1.0)  # 10M followers = 1.0

    # Combine factors
    base_score = (follower_score * 0.6) + (ratio / 10 * 0.3)

    # Verification bonus
    if profile_data.is_verified:
        base_score = min(base_score + 0.1, 1.0)

    return round(base_score, 3)

"""
Sentiment analysis task.

Analyzes the sentiment of collected social posts using AI.
Updates each signal with its sentiment based on related posts.
"""
import logging
from collections import defaultdict
from typing import TYPE_CHECKING, Dict, List

from django.db import transaction

from common.exceptions import IntegrationError
from core.enums import AnalysisType
from integrations.registry import ProviderRegistry
from analysis.models import AnalysisResult
from signals.models import Signal

if TYPE_CHECKING:
    from flows.engine.base import FlowContext

logger = logging.getLogger(__name__)


def _analyze_posts_sentiment(
    ai_provider,
    posts_content: List[dict],
) -> dict:
    """
    Analyze sentiment for a list of posts and return aggregated results.

    Returns dict with sentiment, confidence, breakdown, and sample posts.
    """
    if not posts_content:
        return None

    try:
        sentiment_results = ai_provider.analyze_sentiment(posts_content)
    except Exception as e:
        logger.warning(f"Sentiment analysis failed: {e}")
        return None

    if not sentiment_results:
        return None

    # Count sentiments
    sentiment_counts = {"positive": 0, "neutral": 0, "negative": 0}
    total_confidence = 0.0
    sample_positive = []
    sample_negative = []

    for i, result in enumerate(sentiment_results):
        sentiment = result.sentiment.lower()
        if sentiment in sentiment_counts:
            sentiment_counts[sentiment] += 1
        else:
            sentiment_counts["neutral"] += 1

        total_confidence += result.confidence

        # Collect sample posts
        if i < len(posts_content):
            content = posts_content[i].get("content", "")[:200]
            if sentiment == "positive" and len(sample_positive) < 3:
                sample_positive.append(content)
            elif sentiment == "negative" and len(sample_negative) < 3:
                sample_negative.append(content)

    total_posts = len(sentiment_results)
    positive_pct = (sentiment_counts["positive"] / total_posts) * 100 if total_posts else 0
    neutral_pct = (sentiment_counts["neutral"] / total_posts) * 100 if total_posts else 0
    negative_pct = (sentiment_counts["negative"] / total_posts) * 100 if total_posts else 0
    avg_confidence = total_confidence / total_posts if total_posts else 0

    # Determine overall sentiment
    if sentiment_counts["positive"] > sentiment_counts["negative"]:
        if positive_pct > 50:
            overall_sentiment = "positive"
        else:
            overall_sentiment = "mixed_positive"
    elif sentiment_counts["negative"] > sentiment_counts["positive"]:
        if negative_pct > 50:
            overall_sentiment = "negative"
        else:
            overall_sentiment = "mixed_negative"
    else:
        overall_sentiment = "neutral"

    return {
        "sentiment": overall_sentiment,
        "confidence": avg_confidence,
        "breakdown": {
            "positive_percentage": positive_pct,
            "neutral_percentage": neutral_pct,
            "negative_percentage": negative_pct,
            "sample_positive": sample_positive,
            "sample_negative": sample_negative,
        },
        "post_count": total_posts,
        "raw_results": [r.to_dict() for r in sentiment_results],
    }


def execute_step(context: "FlowContext") -> "FlowContext":
    """
    Execute sentiment analysis step.

    Analyzes sentiment per signal and updates each signal with results.
    Also creates an overall session-level analysis result.

    Args:
        context: Flow context with social posts

    Returns:
        Updated context with sentiment results
    """
    from listening.models import ListeningSession, SocialPost

    logger.info(f"Starting sentiment analysis for session {context.listening_session_id}")

    # Get listening session
    session = ListeningSession.objects.get(id=context.listening_session_id)

    # Get posts from database grouped by signal
    posts_by_signal: Dict[str, List[dict]] = defaultdict(list)
    posts_without_signal: List[dict] = []

    session_posts = SocialPost.objects.filter(
        listening_session=session
    ).select_related('signal')[:500]  # Limit for efficiency

    if not session_posts.exists():
        logger.warning("No social posts available for sentiment analysis")
        return context

    for post in session_posts:
        post_data = {
            "content": post.content,
            "platform": post.platform,
            "author": post.author_username,
        }
        if post.signal_id:
            posts_by_signal[str(post.signal_id)].append(post_data)
        else:
            posts_without_signal.append(post_data)

    logger.info(f"Found posts for {len(posts_by_signal)} signals, {len(posts_without_signal)} unlinked posts")

    # Get AI provider
    try:
        registry = ProviderRegistry()
        ai_provider = registry.get_ai_provider()
    except Exception as e:
        logger.error(f"Failed to get AI provider: {e}")
        raise IntegrationError(
            f"Failed to initialize AI provider: {e}",
            provider="ai",
            original_error=e,
        )

    # Analyze sentiment for each signal
    signal_sentiments = {}
    all_posts_content = []

    failed_signals = []
    for signal_id, posts_content in posts_by_signal.items():
        logger.info(f"Analyzing sentiment for signal {signal_id} ({len(posts_content)} posts)")

        # Limit posts per signal to avoid token limits
        limited_posts = posts_content[:50]
        all_posts_content.extend(limited_posts)

        try:
            result = _analyze_posts_sentiment(ai_provider, limited_posts)

            if result:
                signal_sentiments[signal_id] = result

                # Update signal with sentiment data
                with transaction.atomic():
                    Signal.objects.filter(id=signal_id).update(
                        sentiment=result["sentiment"],
                        sentiment_confidence=result["confidence"],
                        sentiment_breakdown=result["breakdown"],
                        post_count=len(posts_content),
                    )

                logger.info(f"Signal {signal_id}: {result['sentiment']} ({result['confidence']:.2f})")
            else:
                # Update post_count even if sentiment analysis failed
                Signal.objects.filter(id=signal_id).update(post_count=len(posts_content))
                failed_signals.append(signal_id)
                context.add_error(
                    "sentiment_analysis",
                    f"Sentiment analysis returned no results for signal {signal_id}",
                )
        except Exception as e:
            logger.warning(f"Failed to analyze signal {signal_id}: {e}")
            failed_signals.append(signal_id)
            context.add_error(
                "sentiment_analysis",
                f"Failed to analyze signal {signal_id}: {str(e)}",
            )
            # Update post_count even on failure
            try:
                Signal.objects.filter(id=signal_id).update(post_count=len(posts_content))
            except Exception:
                pass

    if failed_signals:
        logger.warning(f"Failed to analyze {len(failed_signals)} signals: {failed_signals}")

    # Also analyze unlinked posts and add to overall
    if posts_without_signal:
        all_posts_content.extend(posts_without_signal[:50])

    # Create overall session sentiment summary
    overall_positive = 0
    overall_neutral = 0
    overall_negative = 0
    total_analyzed = 0
    total_confidence = 0.0

    for signal_id, result in signal_sentiments.items():
        breakdown = result["breakdown"]
        count = result["post_count"]
        total_analyzed += count
        total_confidence += result["confidence"] * count

        overall_positive += breakdown["positive_percentage"] * count / 100
        overall_neutral += breakdown["neutral_percentage"] * count / 100
        overall_negative += breakdown["negative_percentage"] * count / 100

    if total_analyzed > 0:
        overall_positive_pct = (overall_positive / total_analyzed) * 100
        overall_neutral_pct = (overall_neutral / total_analyzed) * 100
        overall_negative_pct = (overall_negative / total_analyzed) * 100
        overall_confidence = total_confidence / total_analyzed

        if overall_positive_pct > overall_negative_pct:
            if overall_positive_pct > 50:
                overall_sentiment = "positive"
            else:
                overall_sentiment = "mixed_positive"
        elif overall_negative_pct > overall_positive_pct:
            if overall_negative_pct > 50:
                overall_sentiment = "negative"
            else:
                overall_sentiment = "mixed_negative"
        else:
            overall_sentiment = "neutral"
    else:
        overall_sentiment = "neutral"
        overall_positive_pct = 0
        overall_neutral_pct = 0
        overall_negative_pct = 0
        overall_confidence = 0

    summary = (
        f"Analyzed {total_analyzed} posts across {len(signal_sentiments)} signals: "
        f"{overall_positive_pct:.1f}% positive, {overall_neutral_pct:.1f}% neutral, "
        f"{overall_negative_pct:.1f}% negative"
    )

    # Store session-level analysis result
    with transaction.atomic():
        analysis_result = AnalysisResult.objects.create(
            analysis_type=AnalysisType.SENTIMENT.value,
            overall_sentiment=overall_sentiment,
            sentiment_confidence=overall_confidence,
            sentiment_breakdown={
                "positive_percentage": overall_positive_pct,
                "neutral_percentage": overall_neutral_pct,
                "negative_percentage": overall_negative_pct,
                "signals_analyzed": len(signal_sentiments),
                "per_signal": {
                    sid: {
                        "sentiment": s["sentiment"],
                        "confidence": s["confidence"],
                        "post_count": s["post_count"],
                    }
                    for sid, s in signal_sentiments.items()
                },
            },
            summary=summary,
            raw_result={
                "signal_count": len(signal_sentiments),
                "total_posts": total_analyzed,
            },
            listening_session=session,
        )

    logger.info(f"Sentiment analysis complete: {overall_sentiment} ({len(signal_sentiments)} signals)")

    # Update context
    context.sentiment_results = {
        "overall_sentiment": overall_sentiment,
        "confidence": overall_confidence,
        "positive_percentage": overall_positive_pct,
        "neutral_percentage": overall_neutral_pct,
        "negative_percentage": overall_negative_pct,
        "signals_analyzed": len(signal_sentiments),
        "analysis_id": str(analysis_result.id),
    }

    return context

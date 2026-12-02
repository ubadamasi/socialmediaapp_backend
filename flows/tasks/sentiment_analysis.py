"""
Sentiment analysis task.

Analyzes the sentiment AND emotion of collected social posts using AI.
Updates each signal with its sentiment + dominant emotion based on related posts.

Also routes AI-detected content flags (hate_speech / harassment /
incitement) into the alerts pipeline via `alerts.services.flag_ai_post`
when their probability crosses `AI_FLAG_THRESHOLD`.
"""
import logging
from collections import defaultdict
from typing import TYPE_CHECKING, Dict, List

from django.db import transaction

from common.exceptions import IntegrationError
from core.enums import AnalysisType, FlagType
from integrations.registry import ProviderRegistry
from integrations.base.ai import model_info
from analysis.models import AnalysisResult
from signals.models import Signal

if TYPE_CHECKING:
    from flows.engine.base import FlowContext

logger = logging.getLogger(__name__)

# Supported emotions, in stable order. Mirrors core.enums.EmotionType values.
EMOTIONS = ["anger", "joy", "sadness", "surprise"]

# AI content-flag types in stable order.
AI_FLAG_TYPES = (
    FlagType.HATE_SPEECH.value,
    FlagType.HARASSMENT.value,
    FlagType.INCITEMENT.value,
)
# Probability threshold below which an AI flag is ignored. Conservative
# default; tuneable in one place.
AI_FLAG_THRESHOLD = 0.5


def _route_ai_flags(*, post_id: str | None, flags: dict, summary: str = "") -> None:
    """
    For each AI flag whose probability >= AI_FLAG_THRESHOLD, create a
    ContentFlag and route it through the alerts bucketing service.

    Caller is expected to pass a `_post_id` from the original SocialPost.
    Missing or unknown post_id is logged and ignored.
    """
    if not post_id or not flags:
        return

    from listening.models import SocialPost
    from alerts.services import flag_ai_post

    try:
        post = SocialPost.objects.get(id=post_id)
    except SocialPost.DoesNotExist:
        logger.warning("AI flag routing: SocialPost %s not found", post_id)
        return

    for flag_type in AI_FLAG_TYPES:
        prob = float(flags.get(flag_type, 0.0))
        if prob >= AI_FLAG_THRESHOLD:
            flag_ai_post(
                post=post,
                flag_type=flag_type,
                confidence=prob,
                summary=summary,
            )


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

    # Accumulate emotion probabilities for averaging
    emotion_sums = {e: 0.0 for e in EMOTIONS}
    samples_by_emotion = {e: [] for e in EMOTIONS}

    for position, result in enumerate(sentiment_results):
        # The post this result is for: by post_index, never by list position (a skipped post would shift the rest,
        # attaching one author's flags to another's post). Results without a usable index pair with no post.
        i = result.post_index if result.post_index is not None else position
        if not 0 <= i < len(posts_content):
            i = len(posts_content)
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

        # Emotion accumulation
        em = result.emotions or {}
        for e in EMOTIONS:
            emotion_sums[e] += float(em.get(e, 0.0))
        if em and i < len(posts_content):
            dominant_post_emotion = max(EMOTIONS, key=lambda e: em.get(e, 0.0))
            if (em.get(dominant_post_emotion, 0.0) > 0
                    and len(samples_by_emotion[dominant_post_emotion]) < 3):
                snippet = posts_content[i].get("content", "")[:200]
                samples_by_emotion[dominant_post_emotion].append(snippet)

        # Content-flag routing into the alerts pipeline. Failures here
        # must not poison the sentiment aggregation pass.
        if i < len(posts_content):
            try:
                _route_ai_flags(
                    post_id=posts_content[i].get("_post_id"),
                    flags=result.flags or {},
                    summary=result.summary or "",
                )
            except Exception:
                logger.warning("AI flag routing failed for index %d", i, exc_info=True)

    total_posts = len(sentiment_results)
    positive_pct = (sentiment_counts["positive"] / total_posts) * 100 if total_posts else 0
    neutral_pct = (sentiment_counts["neutral"] / total_posts) * 100 if total_posts else 0
    negative_pct = (sentiment_counts["negative"] / total_posts) * 100 if total_posts else 0
    avg_confidence = total_confidence / total_posts if total_posts else 0

    # Per-signal emotion averages + argmax
    avg_emotions = (
        {e: emotion_sums[e] / total_posts for e in EMOTIONS} if total_posts else {}
    )
    if avg_emotions and any(v > 0 for v in avg_emotions.values()):
        dominant_emotion = max(avg_emotions, key=avg_emotions.get)
        emotion_confidence = avg_emotions[dominant_emotion]
    else:
        dominant_emotion = None
        emotion_confidence = 0.0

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
        "dominant_emotion": dominant_emotion,
        "emotion_confidence": emotion_confidence,
        "emotion_breakdown": {
            **avg_emotions,
            "samples_by_emotion": samples_by_emotion,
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
        # Only the text and platform go to the AI service; _post_id stays here, for routing flags back to the post.
        # The author is never passed (data minimisation, NDPA 2023).
        post_data = {
            "content": post.content or "",
            "platform": post.platform,
            "_post_id": str(post.id),
        }
        if post.signal_id:
            posts_by_signal[str(post.signal_id)].append(post_data)
        else:
            posts_without_signal.append(post_data)

    logger.info(f"Found posts for {len(posts_by_signal)} signals, {len(posts_without_signal)} unlinked posts")

    # Get the AI analysis service
    try:
        registry = ProviderRegistry()
        ai_provider = registry.get_ai_provider()
    except Exception as e:
        logger.error(f"Failed to get the AI service: {e}")
        raise IntegrationError(
            f"Failed to initialize the AI service: {e}",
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

                # Update signal with sentiment + emotion data
                with transaction.atomic():
                    Signal.objects.filter(id=signal_id).update(
                        sentiment=result["sentiment"],
                        sentiment_confidence=result["confidence"],
                        sentiment_breakdown=result["breakdown"],
                        dominant_emotion=result["dominant_emotion"],
                        emotion_confidence=result["emotion_confidence"],
                        emotion_breakdown=result["emotion_breakdown"],
                        post_count=len(posts_content),
                    )

                logger.info(
                    f"Signal {signal_id}: {result['sentiment']} "
                    f"({result['confidence']:.2f}); emotion={result['dominant_emotion']} "
                    f"({result['emotion_confidence']:.2f})"
                )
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

    # Session-level emotion rollup: weight each signal's vector by its post count
    session_emotion_sums = {e: 0.0 for e in EMOTIONS}
    for sid, s in signal_sentiments.items():
        breakdown = s.get("emotion_breakdown") or {}
        post_count = s.get("post_count", 0)
        for e in EMOTIONS:
            session_emotion_sums[e] += float(breakdown.get(e, 0.0)) * post_count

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

        session_emotion_avg = {
            e: session_emotion_sums[e] / total_analyzed for e in EMOTIONS
        }
        if any(v > 0 for v in session_emotion_avg.values()):
            session_dominant_emotion = max(session_emotion_avg, key=session_emotion_avg.get)
            session_emotion_confidence = session_emotion_avg[session_dominant_emotion]
        else:
            session_dominant_emotion = None
            session_emotion_confidence = 0.0
    else:
        overall_sentiment = "neutral"
        overall_positive_pct = 0
        overall_neutral_pct = 0
        overall_negative_pct = 0
        overall_confidence = 0
        session_emotion_avg = {e: 0.0 for e in EMOTIONS}
        session_dominant_emotion = None
        session_emotion_confidence = 0.0

    summary = (
        f"Analyzed {total_analyzed} posts across {len(signal_sentiments)} signals: "
        f"{overall_positive_pct:.1f}% positive, {overall_neutral_pct:.1f}% neutral, "
        f"{overall_negative_pct:.1f}% negative"
    )
    if session_dominant_emotion:
        summary += (
            f". Dominant emotion: {session_dominant_emotion} "
            f"({session_emotion_confidence * 100:.1f}%)."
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
            dominant_emotion=session_dominant_emotion,
            emotion_confidence=session_emotion_confidence,
            emotion_breakdown={
                **session_emotion_avg,
                "per_signal": {
                    sid: {
                        "dominant": s.get("dominant_emotion"),
                        "confidence": s.get("emotion_confidence", 0.0),
                        "post_count": s["post_count"],
                    }
                    for sid, s in signal_sentiments.items()
                },
            },
            summary=summary,
            raw_result={
                "signal_count": len(signal_sentiments),
                "total_posts": total_analyzed,
                "ai": model_info(ai_provider, "sentiment"),
            },
            listening_session=session,
        )

    logger.info(
        f"Sentiment analysis complete: {overall_sentiment} "
        f"({len(signal_sentiments)} signals); dominant emotion={session_dominant_emotion}"
    )

    # Update context
    context.sentiment_results = {
        "overall_sentiment": overall_sentiment,
        "confidence": overall_confidence,
        "positive_percentage": overall_positive_pct,
        "neutral_percentage": overall_neutral_pct,
        "negative_percentage": overall_negative_pct,
        "signals_analyzed": len(signal_sentiments),
        "dominant_emotion": session_dominant_emotion,
        "emotion_confidence": session_emotion_confidence,
        "emotion_breakdown": session_emotion_avg,
        "analysis_id": str(analysis_result.id),
    }

    return context

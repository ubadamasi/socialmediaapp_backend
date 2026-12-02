"""
Signal discovery task.

Uses AI to analyze news content and discover relevant signals for social listening.
"""
import logging
from typing import TYPE_CHECKING

from django.db import transaction

from common.exceptions import IntegrationError
from core.enums import SignalSource, AnalysisType
from integrations.registry import ProviderRegistry
from integrations.base.ai import model_info
from signals.models import Signal
from analysis.models import AnalysisResult

if TYPE_CHECKING:
    from flows.engine.base import FlowContext

logger = logging.getLogger(__name__)


def execute_step(context: "FlowContext") -> "FlowContext":
    """
    Execute signal discovery step.

    Analyzes news content with AI to extract relevant keywords and hashtags.

    Args:
        context: Flow context with news articles

    Returns:
        Updated context with discovered signals
    """
    from listening.models import ListeningSession

    logger.info(f"Starting signal discovery for session {context.listening_session_id}")

    # Check if we have news articles to analyze
    if not context.news_articles:
        logger.warning("No news articles available for signal discovery")
        return context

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

    # Prepare content for analysis. Content may be missing (null) for some sources: the description stands in.
    news_content = []
    for article in context.news_articles[:20]:  # Limit to 20 articles for efficiency
        description = article.get("description") or ""
        news_content.append({
            "title": article.get("title") or "",
            "description": description,
            "content": (article.get("content") or description)[:1000],  # Truncate long content
        })

    # Get listening session
    session = ListeningSession.objects.get(id=context.listening_session_id)

    # Call AI for signal discovery
    discovery_result = None
    ai_error = None
    try:
        logger.info(f"Analyzing {len(news_content)} articles for signals")
        discovery_result = ai_provider.discover_signals(news_content)
    except Exception as e:
        ai_error = str(e)
        logger.error(f"AI signal discovery failed: {e}")
        context.add_error("signal_discovery", f"AI signal discovery failed: {e}")

    signals_created = []

    if discovery_result:
        # Store analysis result
        with transaction.atomic():
            analysis_result = AnalysisResult.objects.create(
                analysis_type=AnalysisType.SIGNAL_DISCOVERY.value,
                discovered_keywords=discovery_result.keywords,
                discovered_hashtags=discovery_result.hashtags,
                discovered_topics=[
                    {"topic": t.name, "relevance": t.relevance_score}
                    for t in discovery_result.topics
                ],
                summary=f"Discovered {len(discovery_result.keywords)} keywords and {len(discovery_result.hashtags)} hashtags",
                raw_result={**discovery_result.to_dict(), "ai": model_info(ai_provider, "discovery")},
                listening_session=session,
            )

            # Create Signal records
            for keyword in discovery_result.keywords[:10]:  # Limit to top 10
                signal = Signal.objects.create(
                    keyword=keyword,
                    source=SignalSource.AI_DISCOVERED.value,
                    listening_session=session,
                    metadata={"source": "signal_discovery", "analysis_id": str(analysis_result.id)},
                )
                signals_created.append(signal)

            for hashtag in discovery_result.hashtags[:10]:  # Limit to top 10
                # Check if we already created a signal with this as keyword
                clean_hashtag = hashtag.lstrip("#")
                if not Signal.objects.filter(
                    keyword=clean_hashtag,
                    listening_session=session
                ).exists():
                    signal = Signal.objects.create(
                        keyword=clean_hashtag,
                        hashtag=clean_hashtag,
                        source=SignalSource.AI_DISCOVERED.value,
                        listening_session=session,
                        metadata={"source": "signal_discovery", "analysis_id": str(analysis_result.id)},
                    )
                    signals_created.append(signal)

        logger.info(f"Discovered {len(signals_created)} signals from AI")
    else:
        # Fallback: extract keywords from news titles
        logger.warning("Using fallback keyword extraction from news titles")
        with transaction.atomic():
            AnalysisResult.objects.create(
                analysis_type=AnalysisType.SIGNAL_DISCOVERY.value,
                discovered_keywords=[],
                discovered_hashtags=[],
                discovered_topics=[],
                summary=f"AI discovery failed, using fallback. Error: {ai_error}",
                raw_result={"error": ai_error, "fallback": True},
                listening_session=session,
            )

            # Extract simple keywords from titles
            seen_keywords = set()
            for article in context.news_articles[:10]:
                title = article.get("title", "")
                # Simple extraction: use significant words from title
                words = [w.strip(".,!?:;\"'") for w in title.split() if len(w) > 4]
                for word in words[:2]:  # Take first 2 significant words per title
                    if word.lower() not in seen_keywords and word[0].isupper():
                        seen_keywords.add(word.lower())
                        signal = Signal.objects.create(
                            keyword=word,
                            source=SignalSource.NEWS_EXTRACTED.value,
                            listening_session=session,
                            metadata={"source": "fallback_extraction", "from_title": title[:100]},
                        )
                        signals_created.append(signal)
                        if len(signals_created) >= 10:
                            break
                if len(signals_created) >= 10:
                    break

        logger.info(f"Extracted {len(signals_created)} fallback signals from news titles")

    # Update context with discovered signals
    context.discovered_signals = [
        {
            "id": str(s.id),
            "keyword": s.keyword,
            "hashtag": s.hashtag,
        }
        for s in signals_created
    ]

    return context

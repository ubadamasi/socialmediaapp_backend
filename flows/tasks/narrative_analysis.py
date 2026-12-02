"""
Narrative analysis task.

Identifies dominant narratives, themes, and key entities from collected content.
"""
import logging
from typing import TYPE_CHECKING

from django.db import transaction

from common.exceptions import IntegrationError
from core.enums import AnalysisType
from integrations.registry import ProviderRegistry
from integrations.base.ai import model_info
from analysis.models import AnalysisResult

if TYPE_CHECKING:
    from flows.engine.base import FlowContext

logger = logging.getLogger(__name__)


def execute_step(context: "FlowContext") -> "FlowContext":
    """
    Execute narrative analysis step.

    Identifies dominant narratives, themes, and key entities.

    Args:
        context: Flow context with social posts and news articles

    Returns:
        Updated context with narrative analysis results
    """
    from listening.models import ListeningSession

    logger.info(f"Starting narrative analysis for session {context.listening_session_id}")

    # Combine content from news and social posts
    content_items = []

    # Add news articles (content may be missing (null) for some sources: the description stands in)
    for article in context.news_articles[:20]:
        content_items.append({
            "type": "news",
            "title": article.get("title") or "",
            "content": (article.get("content") or article.get("description") or "")[:500],
        })

    # Add social posts
    for post in context.social_posts[:50]:
        content_items.append({
            "type": "social",
            "platform": post.get("platform", ""),
            "content": post.get("content") or "",
        })

    if not content_items:
        logger.warning("No content available for narrative analysis")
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

    # Get listening session
    session = ListeningSession.objects.get(id=context.listening_session_id)

    # Call AI for narrative analysis
    try:
        logger.info(f"Analyzing narratives from {len(content_items)} content items")
        narrative_result = ai_provider.analyze_narrative(content_items)

        # Store analysis result
        with transaction.atomic():
            analysis_result = AnalysisResult.objects.create(
                analysis_type=AnalysisType.NARRATIVE.value,
                dominant_narratives=[
                    {"narrative": n}
                    for n in narrative_result.dominant_narratives
                ],
                themes=[
                    {"theme": t.theme, "prevalence": t.prevalence, "evidence": t.supporting_evidence}
                    for t in narrative_result.themes
                ],
                entities=[
                    {"entity": e.name, "entity_type": e.entity_type, "mention_count": e.mentions}
                    for e in narrative_result.entities
                ],
                summary=narrative_result.summary,
                raw_result={
                    "dominant_narratives": narrative_result.dominant_narratives,
                    "themes": [t.to_dict() for t in narrative_result.themes],
                    "entities": [e.to_dict() for e in narrative_result.entities],
                    "summary": narrative_result.summary,
                    "ai": model_info(ai_provider, "narrative"),
                },
                listening_session=session,
            )

        logger.info(f"Narrative analysis complete: found {len(narrative_result.dominant_narratives)} narratives")

        # Update context
        context.narrative_results = {
            "narratives": [
                {"narrative": n}
                for n in narrative_result.dominant_narratives
            ],
            "themes": [
                {"theme": t.theme, "prevalence": t.prevalence}
                for t in narrative_result.themes
            ],
            "entities": [
                {"entity": e.name, "type": e.entity_type, "mentions": e.mentions}
                for e in narrative_result.entities
            ],
            "analysis_id": str(analysis_result.id),
        }

    except Exception as e:
        error_msg = f"AI narrative analysis failed: {e}"
        logger.error(error_msg)
        context.add_error("narrative_analysis", error_msg)

        # Create a partial result indicating failure
        with transaction.atomic():
            AnalysisResult.objects.create(
                analysis_type=AnalysisType.NARRATIVE.value,
                dominant_narratives=[],
                themes=[],
                entities=[],
                summary=f"Narrative analysis failed: {str(e)[:200]}",
                raw_result={"error": str(e), "content_count": len(content_items)},
                listening_session=session,
            )

        # Don't raise - allow flow to continue
        logger.warning("Narrative analysis failed but continuing flow execution")

    return context

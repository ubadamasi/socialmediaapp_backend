"""
Directed Sentinel Flow implementation.

Executes a focused intelligence gathering pipeline with admin-provided keywords:
1. Social Listening (with admin keywords)
2. Sentiment Analysis
3. Narrative Analysis
4. Enrichment (optional)
"""
import logging

from core.enums import FlowType
from .base import BaseFlow, FlowStep
from flows.tasks import (
    social_listening,
    sentiment_analysis,
    narrative_analysis,
    enrichment,
)

logger = logging.getLogger(__name__)


class DirectedSentinelFlow(BaseFlow):
    """
    Directed Sentinel Flow.

    Uses admin-provided keywords for targeted social listening.
    Skips news ingestion and signal discovery steps.
    """

    flow_name = "directed"
    flow_description = "Targeted intelligence gathering with admin keywords"
    flow_type = FlowType.DIRECTED

    def _setup_steps(self) -> None:
        """Configure the directed flow steps."""

        # Step 1: Social Listening (with admin keywords)
        self.add_step(FlowStep(
            name="social_listening",
            description="Search social media using admin-provided keywords",
            execute=social_listening.execute_step,
        ))

        # Step 2: Sentiment Analysis
        self.add_step(FlowStep(
            name="sentiment_analysis",
            description="Analyze sentiment of collected social posts",
            execute=sentiment_analysis.execute_step,
            depends_on=["social_listening"],
        ))

        # Step 3: Narrative Analysis
        self.add_step(FlowStep(
            name="narrative_analysis",
            description="Identify dominant narratives and themes",
            execute=narrative_analysis.execute_step,
            depends_on=["sentiment_analysis"],
        ))

        # Step 4: Enrichment (optional)
        self.add_step(FlowStep(
            name="enrichment",
            description="Deep scraping for additional context",
            execute=enrichment.execute_step,
            depends_on=["narrative_analysis"],
            optional=True,
        ))

    def validate_context(self, context) -> list[str]:
        """Validate context for directed flow."""
        errors = super().validate_context(context)

        # Directed flow requires keywords/hashtags from admin
        config = context.config or {}
        if not config.get("keywords") and not config.get("hashtags"):
            errors.append("keywords or hashtags must be provided for directed flow")

        return errors

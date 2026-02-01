"""
Autonomous Sentinel Flow implementation.

Executes the full autonomous intelligence gathering pipeline:
1. News Ingestion
2. Signal Discovery (AI-driven)
3. Social Listening
4. Sentiment Analysis
5. Narrative Analysis
6. Enrichment (optional)
"""
import logging

from core.enums import FlowType
from .base import BaseFlow, FlowStep
from flows.tasks import (
    news_ingestion,
    signal_discovery,
    social_listening,
    sentiment_analysis,
    narrative_analysis,
    enrichment,
)

logger = logging.getLogger(__name__)


class AutonomousSentinelFlow(BaseFlow):
    """
    Autonomous Sentinel Flow.

    Starts with news ingestion and uses AI to discover signals
    for social listening. Provides comprehensive intelligence gathering
    with minimal human intervention.
    """

    flow_name = "autonomous"
    flow_description = "Full autonomous intelligence gathering pipeline"
    flow_type = FlowType.AUTONOMOUS

    def _setup_steps(self) -> None:
        """Configure the autonomous flow steps."""

        # Step 1: News Ingestion
        self.add_step(FlowStep(
            name="news_ingestion",
            description="Fetch latest news articles from configured sources",
            execute=news_ingestion.execute_step,
        ))

        # Step 2: Signal Discovery (AI-driven)
        self.add_step(FlowStep(
            name="signal_discovery",
            description="Use AI to discover relevant signals from news content",
            execute=signal_discovery.execute_step,
            depends_on=["news_ingestion"],
        ))

        # Step 3: Social Listening
        self.add_step(FlowStep(
            name="social_listening",
            description="Search social media using discovered signals",
            execute=social_listening.execute_step,
            depends_on=["signal_discovery"],
        ))

        # Step 4: Sentiment Analysis
        self.add_step(FlowStep(
            name="sentiment_analysis",
            description="Analyze sentiment of collected social posts",
            execute=sentiment_analysis.execute_step,
            depends_on=["social_listening"],
        ))

        # Step 5: Narrative Analysis
        self.add_step(FlowStep(
            name="narrative_analysis",
            description="Identify dominant narratives and themes",
            execute=narrative_analysis.execute_step,
            depends_on=["sentiment_analysis"],
        ))

        # Step 6: Enrichment (optional)
        self.add_step(FlowStep(
            name="enrichment",
            description="Deep scraping for additional context",
            execute=enrichment.execute_step,
            depends_on=["narrative_analysis"],
            optional=True,
        ))

    def validate_context(self, context) -> list[str]:
        """Validate context for autonomous flow."""
        errors = super().validate_context(context)

        # Autonomous flow requires news categories configuration
        config = context.config or {}
        if not config.get("news_categories") and not config.get("news_keywords"):
            errors.append("Either news_categories or news_keywords must be configured")

        return errors

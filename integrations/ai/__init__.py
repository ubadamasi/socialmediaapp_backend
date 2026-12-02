"""AI analysis: prompts, response schemas and the analysis service (generation through the BeeSoft Social API)."""
from .analysis import AIAnalysisService
from .schemas import (
    DISCOVERY_RESPONSE_SCHEMA,
    NARRATIVE_RESPONSE_SCHEMA,
    SENTIMENT_RESPONSE_SCHEMA,
    AspectSchema,
    EntitySchema,
    NarrativeSchema,
    SentimentSchema,
    SignalDiscoverySchema,
    ThemeSchema,
    TopicSchema,
)

__all__ = [
    "AIAnalysisService",
    "DISCOVERY_RESPONSE_SCHEMA",
    "SENTIMENT_RESPONSE_SCHEMA",
    "NARRATIVE_RESPONSE_SCHEMA",
    "SignalDiscoverySchema",
    "SentimentSchema",
    "NarrativeSchema",
    "TopicSchema",
    "AspectSchema",
    "EntitySchema",
    "ThemeSchema",
]

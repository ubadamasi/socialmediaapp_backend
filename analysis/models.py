"""
Analysis models for Project Sentinel.

Stores results from AI-driven analysis operations.
"""
from django.db import models

from common.models import BaseModel
from core.enums import AnalysisType, EmotionType, SentimentType


class AnalysisResult(BaseModel):
    """
    Result of AI-driven analysis.

    Stores sentiment analysis, narrative analysis, and signal discovery results.
    """

    class Meta:
        db_table = "analysis_results"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["analysis_type", "created_at"]),
        ]

    analysis_type = models.CharField(
        max_length=50,
        choices=AnalysisType.choices(),
        help_text="Type of analysis performed",
    )

    # Sentiment analysis fields
    overall_sentiment = models.CharField(
        max_length=20,
        choices=SentimentType.choices(),
        null=True,
        blank=True,
        help_text="Overall sentiment classification",
    )
    sentiment_confidence = models.FloatField(
        null=True,
        blank=True,
        help_text="Confidence score for sentiment (0-1)",
    )
    sentiment_breakdown = models.JSONField(
        default=dict,
        blank=True,
        help_text="Detailed sentiment breakdown",
    )

    # Emotion analysis fields (populated alongside sentiment)
    dominant_emotion = models.CharField(
        max_length=20,
        choices=EmotionType.choices(),
        null=True,
        blank=True,
        help_text="Session-level dominant emotion (sentiment-analysis rows only)",
    )
    emotion_confidence = models.FloatField(
        null=True,
        blank=True,
        help_text="Probability of the session-level dominant emotion (0-1)",
    )
    emotion_breakdown = models.JSONField(
        default=dict,
        blank=True,
        help_text="Session-level emotion vector + per-signal map",
    )

    # Narrative analysis fields
    dominant_narratives = models.JSONField(
        default=list,
        blank=True,
        help_text="List of dominant narratives identified",
    )
    themes = models.JSONField(
        default=list,
        blank=True,
        help_text="Identified themes with prevalence scores",
    )
    entities = models.JSONField(
        default=list,
        blank=True,
        help_text="Key entities mentioned",
    )

    # Signal discovery fields (for autonomous flow)
    discovered_keywords = models.JSONField(
        default=list,
        blank=True,
        help_text="Keywords discovered from news analysis",
    )
    discovered_hashtags = models.JSONField(
        default=list,
        blank=True,
        help_text="Hashtags generated for social search",
    )
    discovered_topics = models.JSONField(
        default=list,
        blank=True,
        help_text="Topics identified with relevance scores",
    )

    # General fields
    summary = models.TextField(
        blank=True,
        help_text="AI-generated summary of the analysis",
    )
    raw_result = models.JSONField(
        default=dict,
        blank=True,
        help_text="Full raw result from AI provider",
    )

    # Relationships
    listening_session = models.ForeignKey(
        "listening.ListeningSession",
        on_delete=models.CASCADE,
        related_name="analysis_results",
    )

    def __str__(self):
        return f"{self.analysis_type} for {self.listening_session}"

    @property
    def is_sentiment_analysis(self) -> bool:
        """Check if this is a sentiment analysis result."""
        return self.analysis_type == AnalysisType.SENTIMENT.value

    @property
    def is_narrative_analysis(self) -> bool:
        """Check if this is a narrative analysis result."""
        return self.analysis_type == AnalysisType.NARRATIVE.value

    @property
    def is_signal_discovery(self) -> bool:
        """Check if this is a signal discovery result."""
        return self.analysis_type == AnalysisType.SIGNAL_DISCOVERY.value

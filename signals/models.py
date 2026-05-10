"""
Signal models for Project Sentinel.

Signals represent keywords, hashtags, or topics of interest for monitoring.
"""
from django.conf import settings
from django.db import models

from common.models import BaseModel
from core.enums import EmotionType, SentimentType, SignalSource, SignalStatus


class Signal(BaseModel):
    """
    A detected keyword, hashtag, or topic of interest.

    Signals are the core unit for social listening operations.
    """

    class Meta:
        db_table = "signals"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["keyword"]),
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["source"]),
        ]

    keyword = models.CharField(
        max_length=255,
        help_text="The keyword or search term",
    )
    hashtag = models.CharField(
        max_length=255,
        blank=True,
        help_text="Associated hashtag (without #)",
    )
    source = models.CharField(
        max_length=20,
        choices=SignalSource.choices(),
        default=SignalSource.MANUAL.value,
        help_text="How this signal was discovered",
    )
    status = models.CharField(
        max_length=20,
        choices=SignalStatus.choices(),
        default=SignalStatus.ACTIVE.value,
        help_text="Current status of the signal",
    )
    relevance_score = models.FloatField(
        default=0.0,
        help_text="AI-generated relevance score (0-1)",
    )

    # Sentiment fields
    sentiment = models.CharField(
        max_length=20,
        choices=SentimentType.choices(),
        null=True,
        blank=True,
        help_text="Overall sentiment for posts related to this signal",
    )
    sentiment_confidence = models.FloatField(
        null=True,
        blank=True,
        help_text="Confidence score for sentiment (0-1)",
    )
    sentiment_breakdown = models.JSONField(
        default=dict,
        blank=True,
        help_text="Detailed sentiment breakdown (positive/neutral/negative percentages)",
    )

    # Emotion fields
    dominant_emotion = models.CharField(
        max_length=20,
        choices=EmotionType.choices(),
        null=True,
        blank=True,
        help_text="Dominant emotion across posts related to this signal",
    )
    emotion_confidence = models.FloatField(
        null=True,
        blank=True,
        help_text="Probability of the dominant emotion (0-1)",
    )
    emotion_breakdown = models.JSONField(
        default=dict,
        blank=True,
        help_text="Average probability per emotion (anger/joy/sadness/surprise) plus sample posts",
    )

    post_count = models.IntegerField(
        default=0,
        help_text="Number of posts collected for this signal",
    )

    # Relationships
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_signals",
    )
    listening_session = models.ForeignKey(
        "listening.ListeningSession",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="signals",
    )

    # Metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional signal metadata",
    )

    def __str__(self):
        return f"{self.keyword} ({self.source})"

    @property
    def display_hashtag(self) -> str:
        """Return hashtag with # prefix."""
        if self.hashtag:
            return f"#{self.hashtag}"
        return ""

    def mark_processed(self):
        """Mark signal as processed."""
        self.status = SignalStatus.PROCESSED.value
        self.save(update_fields=["status", "updated_at"])

    def archive(self):
        """Archive the signal."""
        self.status = SignalStatus.ARCHIVED.value
        self.save(update_fields=["status", "updated_at"])

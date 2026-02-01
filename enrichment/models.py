"""
Enrichment models for Project Sentinel.

Stores results from deep scraping and context expansion operations.
"""
from django.db import models

from common.models import BaseModel
from core.enums import EnrichmentType, Platform


class EnrichmentResult(BaseModel):
    """
    Result of deep scraping and context expansion.

    Stores scraped profiles and thread data for enhanced insights.
    """

    class Meta:
        db_table = "enrichment_results"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["enrichment_type", "platform"]),
            models.Index(fields=["target_identifier"]),
        ]

    enrichment_type = models.CharField(
        max_length=50,
        choices=EnrichmentType.choices(),
        help_text="Type of enrichment operation",
    )
    platform = models.CharField(
        max_length=50,
        choices=Platform.choices(),
        help_text="Social media platform",
    )

    # Target information
    target_identifier = models.CharField(
        max_length=255,
        help_text="Username (for profile) or URL (for thread)",
    )

    # Profile enrichment fields
    profile_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Scraped profile information",
    )
    follower_count = models.IntegerField(
        null=True,
        blank=True,
        help_text="Profile follower count",
    )
    following_count = models.IntegerField(
        null=True,
        blank=True,
        help_text="Profile following count",
    )
    is_verified = models.BooleanField(
        default=False,
        help_text="Whether profile is verified",
    )
    influence_score = models.FloatField(
        null=True,
        blank=True,
        help_text="Calculated influence score",
    )

    # Thread enrichment fields
    thread_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Scraped thread/conversation data",
    )
    reply_count = models.IntegerField(
        null=True,
        blank=True,
        help_text="Number of replies in thread",
    )
    participant_count = models.IntegerField(
        null=True,
        blank=True,
        help_text="Number of unique participants",
    )

    # Raw data
    raw_result = models.JSONField(
        default=dict,
        blank=True,
        help_text="Full raw result from scraping provider",
    )

    # Relationships
    listening_session = models.ForeignKey(
        "listening.ListeningSession",
        on_delete=models.CASCADE,
        related_name="enrichment_results",
    )
    social_post = models.ForeignKey(
        "listening.SocialPost",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enrichments",
        help_text="Associated social post (if any)",
    )

    def __str__(self):
        return f"{self.enrichment_type}: {self.target_identifier}"

    @property
    def is_profile_enrichment(self) -> bool:
        """Check if this is profile enrichment."""
        return self.enrichment_type == EnrichmentType.PROFILE.value

    @property
    def is_thread_enrichment(self) -> bool:
        """Check if this is thread enrichment."""
        return self.enrichment_type == EnrichmentType.THREAD.value

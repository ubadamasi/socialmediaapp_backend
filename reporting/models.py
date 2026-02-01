"""
Models for the reporting app.

Provides models for generated reports.
"""
from django.conf import settings
from django.db import models

from common.models import BaseModel


class ReportTemplate:
    """
    Report template definitions.

    These are not database models but constants defining available templates.
    """

    SESSION_SUMMARY = "session_summary"
    SIGNAL_ANALYSIS = "signal_analysis"
    SENTIMENT_REPORT = "sentiment_report"
    TREND_REPORT = "trend_report"

    CHOICES = [
        (SESSION_SUMMARY, "Session Summary Report"),
        (SIGNAL_ANALYSIS, "Signal Analysis Report"),
        (SENTIMENT_REPORT, "Sentiment Analysis Report"),
        (TREND_REPORT, "Trending Topics Report"),
    ]

    DESCRIPTIONS = {
        SESSION_SUMMARY: "Comprehensive overview of a listening session including metrics, posts, and signals.",
        SIGNAL_ANALYSIS: "Deep-dive analysis of a specific signal with related posts and trends.",
        SENTIMENT_REPORT: "Sentiment analysis report showing positive/negative/neutral distribution.",
        TREND_REPORT: "Report on trending topics and emerging signals over a time period.",
    }

    REQUIRED_PARAMS = {
        SESSION_SUMMARY: ["session_id"],
        SIGNAL_ANALYSIS: ["signal_id"],
        SENTIMENT_REPORT: ["session_id"],
        TREND_REPORT: ["days"],
    }


class Report(BaseModel):
    """
    Generated report model.

    Stores metadata about generated reports and their file location.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        GENERATING = "generating", "Generating"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    class Format(models.TextChoices):
        PDF = "pdf", "PDF"
        CSV = "csv", "CSV"
        JSON = "json", "JSON"

    # Report metadata
    name = models.CharField(max_length=255)
    template = models.CharField(max_length=50, choices=ReportTemplate.CHOICES)
    format = models.CharField(max_length=10, choices=Format.choices, default=Format.JSON)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )

    # Configuration used to generate the report
    config = models.JSONField(default=dict, blank=True)

    # Output
    file_path = models.CharField(max_length=500, blank=True)
    file_size = models.PositiveIntegerField(null=True, blank=True)
    content = models.JSONField(null=True, blank=True)  # For JSON reports stored in DB

    # Error tracking
    error_message = models.TextField(blank=True)

    # Relationships
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="reports",
    )
    session = models.ForeignKey(
        "listening.ListeningSession",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports",
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["template", "status"]),
            models.Index(fields=["created_by", "status"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.template})"

    @property
    def is_completed(self):
        return self.status == self.Status.COMPLETED

    @property
    def is_failed(self):
        return self.status == self.Status.FAILED

    def mark_generating(self):
        """Mark report as generating."""
        self.status = self.Status.GENERATING
        self.save(update_fields=["status", "updated_at"])

    def mark_completed(self, content=None, file_path=None, file_size=None):
        """Mark report as completed."""
        self.status = self.Status.COMPLETED
        if content is not None:
            self.content = content
        if file_path:
            self.file_path = file_path
        if file_size:
            self.file_size = file_size
        self.save(update_fields=[
            "status", "content", "file_path", "file_size", "updated_at"
        ])

    def mark_failed(self, error_message):
        """Mark report as failed."""
        self.status = self.Status.FAILED
        self.error_message = error_message
        self.save(update_fields=["status", "error_message", "updated_at"])

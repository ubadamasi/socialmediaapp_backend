"""
Alert models for Project Sentinel.

Three concepts:
- KeywordWatchlist: org-wide rule that flags posts whose content matches
  any of its keywords or regex patterns.
- ContentFlag: a per-post tag (one row per (post × flag_type × source)
  occurrence) carrying severity and provenance.
- Alert: a bucketed work item — `(signal, flag_type, bucket_date)` —
  aggregating one or more `ContentFlag`s for operator triage.
"""
from django.conf import settings
from django.db import models

from common.models import BaseModel
from core.enums import AlertStatus, FlagSource, FlagType


class KeywordWatchlist(BaseModel):
    """
    Org-wide rule list that raises `keyword_match` flags when matched.

    Matching is case-insensitive substring + optional regex. Each rule
    carries its own base severity and optional notification recipient
    override.
    """

    class Meta:
        db_table = "keyword_watchlists"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["is_active"]),
        ]

    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    keywords = models.JSONField(
        default=list,
        blank=True,
        help_text="List of case-insensitive substrings to match in post content",
    )
    regex_patterns = models.JSONField(
        default=list,
        blank=True,
        help_text="List of regex patterns; validated at save",
    )
    flag_type = models.CharField(
        max_length=30,
        choices=FlagType.choices(),
        default=FlagType.KEYWORD_MATCH.value,
        help_text="Flag type produced when this watchlist matches",
    )
    base_severity = models.IntegerField(
        default=50,
        help_text="0-100 baseline severity for matches; engagement / co-occurrence add bumps",
    )
    is_active = models.BooleanField(default=True)
    notification_emails = models.JSONField(
        default=list,
        blank=True,
        help_text="Recipient override for alerts originating from this watchlist; empty = global fallback",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="watchlists",
    )

    def __str__(self):
        return self.name

    def matches(self, text: str) -> list[str]:
        """
        Return list of matched terms / regex patterns; empty if no hits.

        Compiled regex caching is handled by `alerts.matchers`.
        """
        from alerts.matchers import find_matches  # avoid import cycle

        return find_matches(text, self.keywords or [], self.regex_patterns or [])


class ContentFlag(BaseModel):
    """
    A flag raised against a single SocialPost.

    One row per (post × flag_type × source) occurrence. Multiple flags can
    accumulate on the same post (e.g. AI hate_speech + keyword match).
    """

    class Meta:
        db_table = "content_flags"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["flag_type", "created_at"]),
            models.Index(fields=["severity"]),
            models.Index(fields=["post", "flag_type"]),
        ]

    post = models.ForeignKey(
        "listening.SocialPost",
        on_delete=models.CASCADE,
        related_name="flags",
    )
    flag_type = models.CharField(
        max_length=30,
        choices=FlagType.choices(),
    )
    source = models.CharField(
        max_length=20,
        choices=FlagSource.choices(),
    )
    confidence = models.FloatField(
        help_text="0-1; AI probability for AI flags, 1.0 for keyword hits",
    )
    severity = models.IntegerField(
        help_text="0-100; computed at save time via alerts.severity.compute_severity",
    )
    matched_terms = models.JSONField(
        default=list,
        blank=True,
        help_text="For keyword_match flags: which terms / patterns hit",
    )
    watchlist = models.ForeignKey(
        KeywordWatchlist,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="flags",
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Provider-specific raw context (AI snippet, etc.)",
    )

    def __str__(self):
        return f"{self.flag_type} ({self.severity}) on post {self.post_id}"


class Alert(BaseModel):
    """
    Operator-facing triage item, bucketed by (signal, flag_type, day).

    The unique constraint on `(signal, flag_type, bucket_date)` prevents
    flooding the inbox when many posts on one signal trip the same flag
    on the same day.

    Note: SQLite treats NULL as distinct in unique constraints, so
    multiple un-signaled alerts can share the same `(NULL, type, date)`
    triple. That is acceptable for v1 — un-signaled flags are rare.
    """

    class Meta:
        db_table = "alerts"
        ordering = ["-severity", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["signal", "flag_type", "bucket_date"],
                name="alert_bucket_unique",
            ),
        ]
        indexes = [
            models.Index(fields=["status", "severity"]),
            models.Index(fields=["flag_type", "bucket_date"]),
        ]

    signal = models.ForeignKey(
        "signals.Signal",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="alerts",
    )
    listening_session = models.ForeignKey(
        "listening.ListeningSession",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="alerts",
    )
    flag_type = models.CharField(max_length=30, choices=FlagType.choices())
    severity = models.IntegerField(help_text="Max severity across constituent flags (0-100)")
    bucket_date = models.DateField(help_text="UTC date used as the dedup key")
    flag_count = models.IntegerField(default=0)
    flags = models.ManyToManyField(ContentFlag, related_name="alerts", blank=True)

    status = models.CharField(
        max_length=20,
        choices=AlertStatus.choices(),
        default=AlertStatus.NEW.value,
    )
    acknowledged_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="acknowledged_alerts",
    )
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="resolved_alerts",
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolution_note = models.TextField(blank=True)

    last_emailed_severity_band = models.CharField(
        max_length=10,
        blank=True,
        default="",
        help_text="Highest severity band already notified by email; gates re-emails",
    )

    def __str__(self):
        return f"{self.flag_type} alert ({self.severity}) - {self.status}"

"""
Listening models for Project Sentinel.

Contains ListeningSession, NewsArticle, and SocialPost models.
"""
from django.conf import settings
from django.db import models

from common.models import BaseModel
from core.enums import FlowType, FlowStatus, Platform


class ListeningSession(BaseModel):
    """
    A single monitoring operation initiated by an admin.

    Sessions track the progress and configuration of intelligence workflows.
    """

    class Meta:
        db_table = "listening_sessions"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["flow_type"]),
        ]

    name = models.CharField(
        max_length=255,
        help_text="Name of the listening session",
    )
    description = models.TextField(
        blank=True,
        help_text="Description of the session purpose",
    )
    flow_type = models.CharField(
        max_length=20,
        choices=FlowType.choices(),
        help_text="Type of Sentinel Flow",
    )
    status = models.CharField(
        max_length=20,
        choices=FlowStatus.choices(),
        default=FlowStatus.PENDING.value,
        help_text="Current status of the session",
    )

    # Configuration
    config = models.JSONField(
        default=dict,
        blank=True,
        help_text="Session configuration (keywords, categories, filters)",
    )

    # Progress tracking
    started_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When execution started",
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When execution completed",
    )
    error_message = models.TextField(
        blank=True,
        help_text="Error message if failed",
    )

    # Relationships
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="listening_sessions",
    )

    def __str__(self):
        return f"{self.name} ({self.flow_type})"

    @property
    def is_complete(self) -> bool:
        """Check if session is complete."""
        return self.status in [
            FlowStatus.COMPLETED.value,
            FlowStatus.FAILED.value,
            FlowStatus.CANCELLED.value,
        ]

    @property
    def article_count(self) -> int:
        """Count of news articles in session."""
        return self.news_articles.count()

    @property
    def post_count(self) -> int:
        """Count of social posts in session."""
        return self.social_posts.count()


class NewsArticle(BaseModel):
    """
    Ingested news article from external sources.

    Stores news content fetched during listening sessions.
    """

    class Meta:
        db_table = "news_articles"
        ordering = ["-published_at"]
        indexes = [
            models.Index(fields=["created_at"], name="article_created_idx"),
            models.Index(fields=["published_at"]),
            models.Index(fields=["source_name"]),
            models.Index(fields=["article_id"]),
        ]

    article_id = models.CharField(
        max_length=255,
        unique=True,
        help_text="External article identifier",
    )
    title = models.CharField(
        max_length=500,
        help_text="Article title",
    )
    description = models.TextField(
        blank=True,
        help_text="Article description/summary",
    )
    content = models.TextField(
        blank=True,
        help_text="Full article content",
    )
    source_name = models.CharField(
        max_length=255,
        help_text="Name of the news source",
    )
    source_url = models.URLField(
        max_length=2000,
        help_text="URL to the original article",
    )
    published_at = models.DateTimeField(
        help_text="Publication date/time",
    )
    category = models.CharField(
        max_length=100,
        blank=True,
        help_text="News category",
    )
    keywords = models.JSONField(
        default=list,
        blank=True,
        help_text="Article keywords",
    )
    image_url = models.URLField(
        max_length=2000,
        blank=True,
        help_text="Featured image URL",
    )

    # Relationships
    listening_session = models.ForeignKey(
        ListeningSession,
        on_delete=models.CASCADE,
        related_name="news_articles",
    )

    # Raw data
    raw_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Original API response",
    )

    def __str__(self):
        return self.title[:100]


class SocialPost(BaseModel):
    """
    Social media post from listening operations.

    Stores social content collected during listening sessions.
    """

    class Meta:
        db_table = "social_posts"
        ordering = ["-published_at"]
        indexes = [
            # Every list orders by -published_at and the dashboards filter on created_at: without these, each request
            # sorted or scanned the whole table (the load test's bottleneck at 200,000 posts).
            models.Index(fields=["-published_at"], name="post_published_desc_idx"),
            models.Index(fields=["created_at"], name="post_created_idx"),
            models.Index(fields=["platform", "published_at"]),
            models.Index(fields=["author_username"]),
            models.Index(fields=["post_id", "platform"]),
        ]
        unique_together = ["post_id", "platform", "listening_session"]

    post_id = models.CharField(
        max_length=255,
        help_text="External post identifier",
    )
    platform = models.CharField(
        max_length=50,
        choices=Platform.choices(),
        help_text="Social media platform",
    )
    content = models.TextField(
        help_text="Post content/text",
    )

    # Author info
    author_id = models.CharField(
        max_length=255,
        help_text="Author's platform ID",
    )
    author_username = models.CharField(
        max_length=255,
        help_text="Author's username",
    )
    author_display_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Author's display name",
    )

    published_at = models.DateTimeField(
        help_text="Post publication date/time",
    )
    post_url = models.URLField(
        max_length=2000,
        help_text="URL to the original post",
    )

    # Engagement metrics
    engagement = models.JSONField(
        default=dict,
        blank=True,
        help_text="Engagement metrics (likes, shares, etc.)",
    )

    # Content analysis
    hashtags = models.JSONField(
        default=list,
        blank=True,
        help_text="Hashtags in the post",
    )
    mentions = models.JSONField(
        default=list,
        blank=True,
        help_text="User mentions in the post",
    )

    # Relationships
    listening_session = models.ForeignKey(
        ListeningSession,
        on_delete=models.CASCADE,
        related_name="social_posts",
    )
    signal = models.ForeignKey(
        "signals.Signal",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="social_posts",
        help_text="Signal that triggered this post collection",
    )

    # Raw data
    raw_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Original API response",
    )

    def __str__(self):
        return f"{self.platform}:{self.author_username}"

    @property
    def total_engagement(self) -> int:
        """Calculate total engagement."""
        return sum(self.engagement.values()) if self.engagement else 0


class AuthorSuppression(models.Model):
    """
    A social-media author whose posts are never collected (data-subject objection or erasure under NDPA 2023).
    Social listening skips their posts; manage.py erase_author --suppress adds an entry.
    """

    platform = models.CharField(max_length=20)
    handle = models.CharField(max_length=255, help_text="Lower-case, without the leading @.")
    reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "author_suppressions"
        unique_together = [("platform", "handle")]
        ordering = ["platform", "handle"]

    def __str__(self):
        return f"{self.platform}:@{self.handle}"

    @staticmethod
    def normalise(handle):
        return (handle or "").strip().lstrip("@").lower()

    @classmethod
    def suppressed_set(cls):
        """{(platform, handle)} for a whole listening run (one query)."""
        return set(cls.objects.values_list("platform", "handle"))


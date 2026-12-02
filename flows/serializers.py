"""
Serializers for flow execution API.
"""
from rest_framework import serializers

from core.enums import FlowStatus, FlowType, OverlapPolicy, ScheduleFrequency
from flows.models import FlowExecution, FlowSchedule
from flows.services import (
    is_country_code,
    news_settings_errors,
    normalise_country,
    normalise_news_settings,
    validate_flow_config,
)
from integrations.services.news import NEWS_CATEGORIES, normalise_category
from listening.models import ListeningSession, NewsArticle, SocialPost
from signals.models import Signal


class NewsCategoryField(serializers.ChoiceField):
    """
    One of the neutral news categories. A value stored by earlier versions (e.g. "business") is still accepted and
    becomes its neutral category ("economy"), so older API clients and saved forms keep working.
    """

    def __init__(self, **kwargs):
        super().__init__(choices=NEWS_CATEGORIES, **kwargs)

    def to_internal_value(self, data):
        return super().to_internal_value(normalise_category(data) or data)


class FlowInitiationSerializer(serializers.Serializer):
    """Serializer for flow initiation request."""

    name = serializers.CharField(
        max_length=255,
        help_text="Name for the listening session",
    )
    description = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="Description of the session purpose",
    )
    flow_type = serializers.ChoiceField(
        choices=FlowType.choices(),
        help_text="Type of Sentinel Flow to execute",
    )

    # Configuration for autonomous flow
    news_categories = serializers.ListField(
        child=NewsCategoryField(),
        required=False,
        help_text="News categories to monitor (for autonomous flow): " + ", ".join(NEWS_CATEGORIES),
    )
    news_keywords = serializers.ListField(
        child=serializers.CharField(max_length=255),
        required=False,
        help_text="Keywords for news search (for autonomous flow)",
    )

    # Configuration for directed flow
    keywords = serializers.ListField(
        child=serializers.CharField(max_length=255),
        required=False,
        help_text="Keywords for social search (for directed flow)",
    )
    hashtags = serializers.ListField(
        child=serializers.CharField(max_length=255),
        required=False,
        help_text="Hashtags for social search (for directed flow)",
    )

    # Common configuration
    platforms = serializers.ListField(
        child=serializers.ChoiceField(choices=["twitter", "instagram"]),
        required=False,
        default=["twitter", "instagram"],
        help_text="Social media platforms to search",
    )
    country = serializers.CharField(
        max_length=10,
        required=False,
        allow_blank=True,
        allow_null=True,
        default="ng",
        help_text="Two-letter country code (ISO 3166-1 alpha-2) for news filtering; empty means ng",
    )
    max_news_articles = serializers.IntegerField(
        required=False,
        default=50,
        min_value=1,
        max_value=500,
        help_text="Maximum news articles to fetch",
    )
    max_posts_per_keyword = serializers.IntegerField(
        required=False,
        default=100,
        min_value=1,
        max_value=500,
        help_text="Maximum posts per keyword",
    )
    enable_enrichment = serializers.BooleanField(
        required=False,
        default=True,
        help_text="Enable deep scraping enrichment",
    )

    def validate_news_categories(self, value):
        return list(dict.fromkeys(value))  # a legacy value and its neutral category are one category

    def validate_country(self, value):
        if not is_country_code(value):
            raise serializers.ValidationError("Use a two-letter country code (ISO 3166-1 alpha-2), e.g. ng.")
        return normalise_country(value)

    def validate(self, attrs):
        """Validate flow configuration based on flow type."""
        flow_type = attrs.get("flow_type")

        if flow_type == FlowType.AUTONOMOUS.value:
            # Autonomous flow needs news configuration
            if not attrs.get("news_categories") and not attrs.get("news_keywords"):
                raise serializers.ValidationError(
                    "Autonomous flow requires either news_categories or news_keywords"
                )

        elif flow_type == FlowType.DIRECTED.value:
            # Directed flow needs keywords/hashtags
            if not attrs.get("keywords") and not attrs.get("hashtags"):
                raise serializers.ValidationError(
                    "Directed flow requires either keywords or hashtags"
                )

        return attrs


class FlowExecutionSerializer(serializers.ModelSerializer):
    """Serializer for flow execution details."""

    session_name = serializers.CharField(
        source="listening_session.name",
        read_only=True,
    )
    initiated_by_email = serializers.CharField(
        source="initiated_by.email",
        read_only=True,
    )
    duration = serializers.SerializerMethodField()

    class Meta:
        model = FlowExecution
        fields = [
            "id",
            "flow_type",
            "status",
            "current_step",
            "completed_steps",
            "total_steps",
            "progress_percentage",
            "started_at",
            "completed_at",
            "duration",
            "error_message",
            "error_step",
            "task_id",
            "session_name",
            "initiated_by_email",
            "listening_session",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_duration(self, obj):
        """Get human-readable duration."""
        seconds = obj.duration_seconds
        if seconds is None:
            return None
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            return f"{int(seconds // 60)}m {int(seconds % 60)}s"
        else:
            return f"{int(seconds // 3600)}h {int((seconds % 3600) // 60)}m"


class FlowExecutionListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for flow execution list."""

    session_name = serializers.CharField(
        source="listening_session.name",
        read_only=True,
    )

    class Meta:
        model = FlowExecution
        fields = [
            "id",
            "flow_type",
            "status",
            "progress_percentage",
            "session_name",
            "started_at",
            "completed_at",
            "created_at",
        ]
        read_only_fields = fields


class FlowTerminateSerializer(serializers.Serializer):
    """Serializer for flow termination request."""

    reason = serializers.CharField(
        required=False,
        allow_blank=True,
        default="Terminated by user",
        help_text="Reason for termination",
    )


# ---------------------------------------------------------------------------
# Progress-detail serializers — compact representations for real-time updates
# ---------------------------------------------------------------------------

class ProgressNewsArticleSerializer(serializers.ModelSerializer):
    """Compact news article for flow progress."""

    class Meta:
        model = NewsArticle
        fields = [
            "id",
            "article_id",
            "title",
            "source_name",
            "source_url",
            "published_at",
            "category",
            "keywords",
            "image_url",
        ]
        read_only_fields = fields


class ProgressPostSerializer(serializers.ModelSerializer):
    """Compact social post for flow progress — nested under its signal."""

    total_engagement = serializers.IntegerField(read_only=True)

    class Meta:
        model = SocialPost
        fields = [
            "id",
            "post_id",
            "platform",
            "content",
            "author_username",
            "author_display_name",
            "published_at",
            "post_url",
            "engagement",
            "total_engagement",
            "hashtags",
            "mentions",
        ]
        read_only_fields = fields


class ProgressSignalSerializer(serializers.ModelSerializer):
    """Signal with sentiment and nested posts for flow progress."""

    display_hashtag = serializers.CharField(read_only=True)
    posts = serializers.SerializerMethodField()

    class Meta:
        model = Signal
        fields = [
            "id",
            "keyword",
            "hashtag",
            "display_hashtag",
            "source",
            "status",
            "relevance_score",
            "sentiment",
            "sentiment_confidence",
            "sentiment_breakdown",
            "dominant_emotion",
            "emotion_confidence",
            "emotion_breakdown",
            "post_count",
            "posts",
            "created_at",
        ]
        read_only_fields = fields

    def get_posts(self, obj):
        """Return posts collected for this signal, newest first."""
        posts = obj.social_posts.order_by("-published_at")[:50]
        return ProgressPostSerializer(posts, many=True).data


class ProgressAnalysisSerializer(serializers.Serializer):
    """Compact analysis result for flow progress."""

    id = serializers.UUIDField()
    analysis_type = serializers.CharField()
    overall_sentiment = serializers.CharField(allow_null=True)
    sentiment_confidence = serializers.FloatField(allow_null=True)
    sentiment_breakdown = serializers.DictField()
    dominant_emotion = serializers.CharField(allow_null=True)
    emotion_confidence = serializers.FloatField(allow_null=True)
    emotion_breakdown = serializers.DictField()
    dominant_narratives = serializers.ListField()
    themes = serializers.ListField()
    summary = serializers.CharField()
    created_at = serializers.DateTimeField()


class ProgressEnrichmentSerializer(serializers.Serializer):
    """Compact enrichment result for flow progress."""

    id = serializers.UUIDField()
    enrichment_type = serializers.CharField()
    platform = serializers.CharField()
    target_identifier = serializers.CharField()
    follower_count = serializers.IntegerField(allow_null=True)
    is_verified = serializers.BooleanField()
    influence_score = serializers.FloatField(allow_null=True)
    reply_count = serializers.IntegerField(allow_null=True)
    participant_count = serializers.IntegerField(allow_null=True)
    created_at = serializers.DateTimeField()


# ---------------------------------------------------------------------------
# FlowSchedule — recurring flow templates
# ---------------------------------------------------------------------------

class FlowScheduleSerializer(serializers.ModelSerializer):
    """Full serializer for FlowSchedule (create, retrieve, update)."""

    created_by_email = serializers.CharField(source="created_by.email", read_only=True)

    class Meta:
        model = FlowSchedule
        fields = [
            "id",
            "name",
            "description",
            "flow_type",
            "config",
            "frequency",
            "time_of_day",
            "day_of_week",
            "day_of_month",
            "is_active",
            "overlap_policy",
            "last_run_at",
            "next_run_at",
            "created_by_email",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "last_run_at",
            "next_run_at",
            "created_by_email",
            "created_at",
            "updated_at",
        ]

    def validate_day_of_month(self, value):
        if value is not None and not (1 <= value <= 28):
            raise serializers.ValidationError(
                "day_of_month must be between 1 and 28 (capped to avoid month-end edge cases)"
            )
        return value

    def validate_day_of_week(self, value):
        if value is not None and not (0 <= value <= 6):
            raise serializers.ValidationError(
                "day_of_week must be between 0 (Monday) and 6 (Sunday)"
            )
        return value

    def validate_config(self, value):
        """Country and news categories in the news service's vocabulary (legacy categories are mapped)."""
        if value is None:
            return value
        if not isinstance(value, dict):
            raise serializers.ValidationError("config must be an object")
        errors = news_settings_errors(value)
        if errors:
            raise serializers.ValidationError(errors)
        return normalise_news_settings(value)

    def validate(self, attrs):
        # Merge with existing instance for partial updates
        merged = {**(self.instance.__dict__ if self.instance else {}), **attrs}
        frequency = merged.get("frequency")
        flow_type = merged.get("flow_type")
        config = merged.get("config", {}) or {}

        if frequency == ScheduleFrequency.WEEKLY.value and merged.get("day_of_week") is None:
            raise serializers.ValidationError(
                {"day_of_week": "Required for weekly frequency"}
            )
        if frequency == ScheduleFrequency.MONTHLY.value and merged.get("day_of_month") is None:
            raise serializers.ValidationError(
                {"day_of_month": "Required for monthly frequency"}
            )

        if flow_type:
            errors = validate_flow_config(flow_type, config)
            if errors:
                raise serializers.ValidationError({"config": errors})

        return attrs


class FlowScheduleListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for FlowSchedule list views."""

    class Meta:
        model = FlowSchedule
        fields = [
            "id",
            "name",
            "flow_type",
            "frequency",
            "is_active",
            "last_run_at",
            "next_run_at",
            "created_at",
        ]
        read_only_fields = fields

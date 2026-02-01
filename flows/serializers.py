"""
Serializers for flow execution API.
"""
from rest_framework import serializers

from core.enums import FlowType, FlowStatus
from flows.models import FlowExecution
from listening.models import ListeningSession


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
        child=serializers.CharField(max_length=100),
        required=False,
        help_text="News categories to monitor (for autonomous flow)",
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
        default="ng",
        help_text="Country code for news filtering",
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


class FlowCancelSerializer(serializers.Serializer):
    """Serializer for flow cancellation request."""

    reason = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="Reason for cancellation",
    )

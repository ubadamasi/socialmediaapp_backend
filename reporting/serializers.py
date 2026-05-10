"""
Serializers for reporting API.
"""
from rest_framework import serializers

from reporting.models import Report, ReportTemplate


class SystemOverviewSerializer(serializers.Serializer):
    """Serializer for system overview response."""

    sessions = serializers.DictField()
    content = serializers.DictField()
    signals = serializers.DictField()
    analysis = serializers.DictField()
    flows = serializers.DictField()


class SessionSummarySerializer(serializers.Serializer):
    """Serializer for session summary response."""

    session = serializers.DictField()
    metrics = serializers.DictField()
    platform_breakdown = serializers.DictField()
    sentiment = serializers.DictField(allow_null=True)
    emotion = serializers.DictField(allow_null=True)
    narratives = serializers.DictField(allow_null=True)
    alerts = serializers.DictField(allow_null=True)
    top_posts = serializers.ListField()
    flow = serializers.DictField(allow_null=True)


class TrendingSignalSerializer(serializers.Serializer):
    """Serializer for trending signal data."""

    id = serializers.CharField()
    keyword = serializers.CharField()
    hashtag = serializers.CharField()
    source = serializers.CharField()
    post_count = serializers.IntegerField()
    relevance_score = serializers.FloatField()


class SentimentTrendSerializer(serializers.Serializer):
    """Serializer for sentiment trend data."""

    date = serializers.CharField()
    positive = serializers.IntegerField()
    neutral = serializers.IntegerField()
    negative = serializers.IntegerField()


class ExportRequestSerializer(serializers.Serializer):
    """Serializer for data export requests."""

    # Note: Using 'export_format' instead of 'format' to avoid conflict
    # with DRF's built-in format suffix handling
    export_format = serializers.ChoiceField(
        choices=["csv", "json"],
        default="csv",
        help_text="Export format (csv or json)",
    )
    data_type = serializers.ChoiceField(
        choices=["posts", "articles", "signals", "full"],
        default="posts",
        help_text="Type of data to export",
    )


class ReportTemplateSerializer(serializers.Serializer):
    """Serializer for report template info."""

    id = serializers.CharField()
    name = serializers.CharField()
    description = serializers.CharField()
    required_params = serializers.ListField(child=serializers.CharField())


class ReportGenerateRequestSerializer(serializers.Serializer):
    """Serializer for report generation request."""

    template = serializers.ChoiceField(
        choices=[t[0] for t in ReportTemplate.CHOICES],
        help_text="Report template to use",
    )
    name = serializers.CharField(
        required=False,
        max_length=255,
        help_text="Custom name for the report",
    )
    format = serializers.ChoiceField(
        choices=["json", "csv", "pdf"],
        default="json",
        help_text="Output format",
    )
    session_id = serializers.UUIDField(
        required=False,
        help_text="Session ID (required for session-based reports)",
    )
    signal_id = serializers.UUIDField(
        required=False,
        help_text="Signal ID (required for signal_analysis template)",
    )
    days = serializers.IntegerField(
        required=False,
        min_value=1,
        max_value=365,
        default=7,
        help_text="Number of days for trend reports",
    )
    options = serializers.DictField(
        required=False,
        default=dict,
        help_text="Additional options (include_posts, include_charts, etc.)",
    )

    def validate(self, data):
        """Validate required parameters based on template."""
        template = data.get("template")
        required_params = ReportTemplate.REQUIRED_PARAMS.get(template, [])

        for param in required_params:
            if param not in data or data.get(param) is None:
                raise serializers.ValidationError(
                    {param: f"{param} is required for {template} template"}
                )

        return data


class ReportListSerializer(serializers.ModelSerializer):
    """Serializer for report list view."""

    created_by_email = serializers.CharField(
        source="created_by.email",
        read_only=True,
        allow_null=True,
    )
    session_name = serializers.CharField(
        source="session.name",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = Report
        fields = [
            "id",
            "name",
            "template",
            "format",
            "status",
            "file_size",
            "created_by_email",
            "session_name",
            "created_at",
        ]
        read_only_fields = fields


class ReportDetailSerializer(serializers.ModelSerializer):
    """Serializer for report detail view."""

    created_by_email = serializers.CharField(
        source="created_by.email",
        read_only=True,
        allow_null=True,
    )
    session_name = serializers.CharField(
        source="session.name",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = Report
        fields = [
            "id",
            "name",
            "template",
            "format",
            "status",
            "config",
            "content",
            "file_path",
            "file_size",
            "error_message",
            "created_by_email",
            "session_name",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

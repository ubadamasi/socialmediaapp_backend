"""
Serializers for alerts API.
"""
from rest_framework import serializers

from alerts.matchers import validate_regex
from alerts.models import Alert, ContentFlag, KeywordWatchlist
from core.enums import SeverityBand


class KeywordWatchlistSerializer(serializers.ModelSerializer):
    """Full serializer for KeywordWatchlist (create / retrieve / update)."""

    created_by_email = serializers.CharField(
        source="created_by.email", read_only=True, allow_null=True,
    )

    class Meta:
        model = KeywordWatchlist
        fields = [
            "id",
            "name",
            "description",
            "keywords",
            "regex_patterns",
            "flag_type",
            "base_severity",
            "is_active",
            "notification_emails",
            "created_by_email",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by_email", "created_at", "updated_at"]

    def validate_base_severity(self, value):
        if not (0 <= value <= 100):
            raise serializers.ValidationError("base_severity must be between 0 and 100")
        return value

    def validate_regex_patterns(self, value):
        for pat in value or []:
            if not validate_regex(pat):
                raise serializers.ValidationError(f"Invalid regex pattern: {pat!r}")
        return value

    def validate_notification_emails(self, value):
        for email in value or []:
            # Lightweight format check; serializer-level only
            if "@" not in (email or ""):
                raise serializers.ValidationError(f"Invalid email: {email!r}")
        return value


class KeywordWatchlistListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for watchlist list views."""

    class Meta:
        model = KeywordWatchlist
        fields = [
            "id",
            "name",
            "flag_type",
            "base_severity",
            "is_active",
            "created_at",
        ]
        read_only_fields = fields


class ContentFlagSerializer(serializers.ModelSerializer):
    """Read-only serializer for individual flags inside an alert."""

    post_id = serializers.UUIDField(source="post.id", read_only=True, allow_null=True)
    post_content_preview = serializers.SerializerMethodField()
    post_author = serializers.CharField(
        source="post.author_username", read_only=True, allow_null=True,
    )
    post_platform = serializers.CharField(
        source="post.platform", read_only=True, allow_null=True,
    )

    class Meta:
        model = ContentFlag
        fields = [
            "id",
            "post_id",
            "post_content_preview",
            "post_author",
            "post_platform",
            "flag_type",
            "source",
            "confidence",
            "severity",
            "matched_terms",
            "watchlist",
            "metadata",
            "created_at",
        ]
        read_only_fields = fields

    def get_post_content_preview(self, obj):
        if not obj.post:
            return ""
        content = obj.post.content or ""
        return content[:200] + ("…" if len(content) > 200 else "")


class AlertListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for alert list views."""

    severity_band = serializers.SerializerMethodField()
    signal_keyword = serializers.CharField(
        source="signal.keyword", read_only=True, allow_null=True,
    )
    session_name = serializers.CharField(
        source="listening_session.name", read_only=True, allow_null=True,
    )

    class Meta:
        model = Alert
        fields = [
            "id",
            "flag_type",
            "severity",
            "severity_band",
            "status",
            "bucket_date",
            "flag_count",
            "signal",
            "signal_keyword",
            "listening_session",
            "session_name",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_severity_band(self, obj):
        return SeverityBand.from_score(obj.severity).value


class AlertDetailSerializer(AlertListSerializer):
    """Detail serializer adding embedded flags + lifecycle metadata."""

    flags_preview = serializers.SerializerMethodField()
    acknowledged_by_email = serializers.CharField(
        source="acknowledged_by.email", read_only=True, allow_null=True,
    )
    resolved_by_email = serializers.CharField(
        source="resolved_by.email", read_only=True, allow_null=True,
    )

    class Meta(AlertListSerializer.Meta):
        fields = AlertListSerializer.Meta.fields + [
            "flags_preview",
            "acknowledged_by_email",
            "acknowledged_at",
            "resolved_by_email",
            "resolved_at",
            "resolution_note",
            "last_emailed_severity_band",
        ]
        read_only_fields = fields

    def get_flags_preview(self, obj):
        flags = obj.flags.select_related("post", "watchlist").order_by("-severity")[:10]
        return ContentFlagSerializer(flags, many=True).data


class AlertResolveSerializer(serializers.Serializer):
    """Body for the resolve action."""

    note = serializers.CharField(
        required=False, allow_blank=True, default="",
        help_text="Optional resolution note",
    )

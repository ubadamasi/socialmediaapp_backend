"""
Serializers for the signals app.

Provides serialization for Signal model and related data.
"""
from rest_framework import serializers

from signals.models import Signal
from listening.serializers import SocialPostListSerializer


class SignalListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for signal list view."""

    display_hashtag = serializers.CharField(read_only=True)
    session_name = serializers.CharField(
        source="listening_session.name",
        read_only=True,
        allow_null=True,
    )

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
            "dominant_emotion",
            "emotion_confidence",
            "post_count",
            "session_name",
            "created_at",
        ]
        read_only_fields = fields


class SignalDetailSerializer(serializers.ModelSerializer):
    """Full serializer for signal detail view with posts."""

    display_hashtag = serializers.CharField(read_only=True)
    top_posts = serializers.SerializerMethodField()
    session_name = serializers.CharField(
        source="listening_session.name",
        read_only=True,
        allow_null=True,
    )
    listening_session_id = serializers.UUIDField(
        source="listening_session.id",
        read_only=True,
        allow_null=True,
    )
    created_by_email = serializers.CharField(
        source="created_by.email",
        read_only=True,
        allow_null=True,
    )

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
            "metadata",
            "top_posts",
            "session_name",
            "listening_session_id",
            "created_by_email",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_top_posts(self, obj):
        """Get top 10 posts by engagement."""
        posts = list(obj.social_posts.all()[:50])
        posts.sort(key=lambda p: p.total_engagement, reverse=True)
        return SocialPostListSerializer(posts[:10], many=True).data


class RelatedSignalSerializer(serializers.ModelSerializer):
    """Serializer for related signals."""

    display_hashtag = serializers.CharField(read_only=True)
    similarity_reason = serializers.CharField(read_only=True, required=False)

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
            "dominant_emotion",
            "emotion_confidence",
            "post_count",
            "similarity_reason",
        ]
        read_only_fields = fields


class SignalEnrichmentRequestSerializer(serializers.Serializer):
    """Serializer for signal enrichment request."""

    max_profiles = serializers.IntegerField(
        required=False,
        default=10,
        min_value=1,
        max_value=50,
        help_text="Maximum number of profiles to enrich",
    )
    max_threads = serializers.IntegerField(
        required=False,
        default=5,
        min_value=1,
        max_value=20,
        help_text="Maximum number of threads to enrich",
    )
    platforms = serializers.ListField(
        child=serializers.ChoiceField(choices=["twitter", "instagram"]),
        required=False,
        default=["twitter", "instagram"],
        help_text="Platforms to enrich",
    )

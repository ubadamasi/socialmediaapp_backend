"""
Serializers for the listening app.

Provides serialization for NewsArticle and SocialPost models.
"""
from rest_framework import serializers

from listening.models import ListeningSession, NewsArticle, SocialPost


class NewsArticleListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for news article list view."""

    session_name = serializers.CharField(
        source="listening_session.name",
        read_only=True,
    )

    class Meta:
        model = NewsArticle
        fields = [
            "id",
            "article_id",
            "title",
            "description",
            "source_name",
            "source_url",
            "published_at",
            "category",
            "image_url",
            "session_name",
            "created_at",
        ]
        read_only_fields = fields


class NewsArticleDetailSerializer(serializers.ModelSerializer):
    """Full serializer for news article detail view."""

    session_name = serializers.CharField(
        source="listening_session.name",
        read_only=True,
    )
    listening_session_id = serializers.UUIDField(
        source="listening_session.id",
        read_only=True,
    )

    class Meta:
        model = NewsArticle
        fields = [
            "id",
            "article_id",
            "title",
            "description",
            "content",
            "source_name",
            "source_url",
            "published_at",
            "category",
            "keywords",
            "image_url",
            "session_name",
            "listening_session_id",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class SocialPostListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for social post list view."""

    total_engagement = serializers.IntegerField(read_only=True)
    signal_keyword = serializers.CharField(
        source="signal.keyword",
        read_only=True,
        allow_null=True,
    )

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
            "total_engagement",
            "signal_keyword",
            "created_at",
        ]
        read_only_fields = fields


class SocialPostDetailSerializer(serializers.ModelSerializer):
    """Full serializer for social post detail view."""

    total_engagement = serializers.IntegerField(read_only=True)
    session_name = serializers.CharField(
        source="listening_session.name",
        read_only=True,
    )
    signal_keyword = serializers.CharField(
        source="signal.keyword",
        read_only=True,
        allow_null=True,
    )
    signal_id = serializers.UUIDField(
        source="signal.id",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = SocialPost
        fields = [
            "id",
            "post_id",
            "platform",
            "content",
            "author_id",
            "author_username",
            "author_display_name",
            "published_at",
            "post_url",
            "engagement",
            "total_engagement",
            "hashtags",
            "mentions",
            "session_name",
            "listening_session",
            "signal_id",
            "signal_keyword",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class ListeningSessionSerializer(serializers.ModelSerializer):
    """Serializer for listening session."""

    # The counts come from the list query's annotations (_article_count, _post_count: one query for the page instead
    # of two per session); without them, from the model's properties.
    article_count = serializers.SerializerMethodField()
    post_count = serializers.SerializerMethodField()
    created_by_email = serializers.CharField(
        source="created_by.email",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = ListeningSession
        fields = [
            "id",
            "name",
            "description",
            "flow_type",
            "status",
            "config",
            "started_at",
            "completed_at",
            "article_count",
            "post_count",
            "created_by_email",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_article_count(self, obj) -> int:
        value = getattr(obj, "_article_count", None)
        return obj.article_count if value is None else value

    def get_post_count(self, obj) -> int:
        value = getattr(obj, "_post_count", None)
        return obj.post_count if value is None else value

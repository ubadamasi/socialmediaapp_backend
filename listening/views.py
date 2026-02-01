"""
Views for the listening app.

Provides API endpoints for NewsArticle and SocialPost resources.
"""
from datetime import timedelta

from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.enums import RoleLevel
from listening.models import NewsArticle, SocialPost, ListeningSession
from listening.serializers import (
    NewsArticleListSerializer,
    NewsArticleDetailSerializer,
    SocialPostListSerializer,
    SocialPostDetailSerializer,
    ListeningSessionSerializer,
)
from users.mixins import ModulePermissionMixin, OwnerFilterMixin
from users.permissions import HasModulePermission


class NewsArticleViewSet(ModulePermissionMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for news articles.

    Provides list, retrieve, and filtering capabilities for news articles.

    Permissions:
    - view: Viewer+
    """

    queryset = NewsArticle.objects.select_related("listening_session").all()
    permission_classes = [IsAuthenticated, HasModulePermission]
    permission_module = "listening"

    def get_serializer_class(self):
        if self.action == "list":
            return NewsArticleListSerializer
        return NewsArticleDetailSerializer

    def get_queryset(self):
        """Apply filters based on query parameters."""
        qs = super().get_queryset()

        # Filter by source
        source = self.request.query_params.get("source")
        if source:
            qs = qs.filter(source_name__icontains=source)

        # Filter by category
        category = self.request.query_params.get("category")
        if category:
            qs = qs.filter(category__iexact=category)

        # Search in title and content
        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(
                Q(title__icontains=search) | Q(content__icontains=search)
            )

        # Date range filters
        date_from = self.request.query_params.get("date_from")
        if date_from:
            qs = qs.filter(published_at__gte=date_from)

        date_to = self.request.query_params.get("date_to")
        if date_to:
            qs = qs.filter(published_at__lte=date_to)

        # Filter by session
        session_id = self.request.query_params.get("session_id")
        if session_id:
            qs = qs.filter(listening_session_id=session_id)

        return qs

    @action(detail=False, methods=["get"])
    def recent(self, request):
        """Get articles from the last 24 hours."""
        cutoff = timezone.now() - timedelta(hours=24)
        articles = self.get_queryset().filter(published_at__gte=cutoff)[:50]
        serializer = NewsArticleListSerializer(articles, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="by-session/(?P<session_id>[^/.]+)")
    def by_session(self, request, session_id=None):
        """Get all articles for a specific session."""
        articles = self.get_queryset().filter(listening_session_id=session_id)
        page = self.paginate_queryset(articles)
        if page is not None:
            serializer = NewsArticleListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = NewsArticleListSerializer(articles, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def sources(self, request):
        """Get list of unique news sources."""
        sources = (
            NewsArticle.objects
            .values_list("source_name", flat=True)
            .distinct()
            .order_by("source_name")
        )
        return Response({"sources": list(sources)})

    @action(detail=False, methods=["get"])
    def categories(self, request):
        """Get list of unique categories."""
        categories = (
            NewsArticle.objects
            .exclude(category="")
            .values_list("category", flat=True)
            .distinct()
            .order_by("category")
        )
        return Response({"categories": list(categories)})


class SocialPostViewSet(ModulePermissionMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for social posts.

    Provides list, retrieve, and filtering capabilities for social posts.

    Permissions:
    - view: Viewer+
    """

    queryset = SocialPost.objects.select_related(
        "listening_session",
        "signal",
    ).all()
    permission_classes = [IsAuthenticated, HasModulePermission]
    permission_module = "listening"

    def get_serializer_class(self):
        if self.action == "list":
            return SocialPostListSerializer
        return SocialPostDetailSerializer

    def get_queryset(self):
        """Apply filters based on query parameters."""
        qs = super().get_queryset()

        # Filter by platform
        platform = self.request.query_params.get("platform")
        if platform:
            qs = qs.filter(platform=platform)

        # Filter by author
        author = self.request.query_params.get("author")
        if author:
            qs = qs.filter(author_username__icontains=author)

        # Search in content
        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(content__icontains=search)

        # Date range filters
        date_from = self.request.query_params.get("date_from")
        if date_from:
            qs = qs.filter(published_at__gte=date_from)

        date_to = self.request.query_params.get("date_to")
        if date_to:
            qs = qs.filter(published_at__lte=date_to)

        # Filter by session
        session_id = self.request.query_params.get("session_id")
        if session_id:
            qs = qs.filter(listening_session_id=session_id)

        # Filter by signal
        signal_id = self.request.query_params.get("signal_id")
        if signal_id:
            qs = qs.filter(signal_id=signal_id)

        return qs

    @action(detail=False, methods=["get"])
    def recent(self, request):
        """Get posts from the last 24 hours."""
        cutoff = timezone.now() - timedelta(hours=24)
        posts = self.get_queryset().filter(published_at__gte=cutoff)[:100]
        serializer = SocialPostListSerializer(posts, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="by-session/(?P<session_id>[^/.]+)")
    def by_session(self, request, session_id=None):
        """Get all posts for a specific session."""
        posts = self.get_queryset().filter(listening_session_id=session_id)
        page = self.paginate_queryset(posts)
        if page is not None:
            serializer = SocialPostListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = SocialPostListSerializer(posts, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="by-signal/(?P<signal_id>[^/.]+)")
    def by_signal(self, request, signal_id=None):
        """Get all posts for a specific signal."""
        posts = self.get_queryset().filter(signal_id=signal_id)
        page = self.paginate_queryset(posts)
        if page is not None:
            serializer = SocialPostListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = SocialPostListSerializer(posts, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def top_engaged(self, request):
        """Get top engaged posts."""
        days = int(request.query_params.get("days", 7))
        limit = int(request.query_params.get("limit", 20))

        # Validate parameters
        days = min(max(days, 1), 90)
        limit = min(max(limit, 1), 100)

        cutoff = timezone.now() - timedelta(days=days)
        posts = list(self.get_queryset().filter(published_at__gte=cutoff))

        # Sort by total engagement
        posts.sort(key=lambda p: p.total_engagement, reverse=True)
        posts = posts[:limit]

        serializer = SocialPostListSerializer(posts, many=True)
        return Response(serializer.data)


class ListeningSessionViewSet(
    ModulePermissionMixin,
    OwnerFilterMixin,
    viewsets.ReadOnlyModelViewSet
):
    """
    ViewSet for listening sessions.

    Provides list and retrieve capabilities for sessions.

    Permissions:
    - view: Viewer+
    """

    queryset = ListeningSession.objects.select_related("created_by").all()
    serializer_class = ListeningSessionSerializer
    permission_classes = [IsAuthenticated, HasModulePermission]
    permission_module = "listening"
    owner_field = "created_by"
    owner_filter_level = RoleLevel.ADMINISTRATOR

    def get_queryset(self):
        """Apply filters based on query parameters (owner filter handled by mixin)."""
        qs = super().get_queryset()

        # Filter by status
        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)

        # Filter by flow type
        flow_type = self.request.query_params.get("flow_type")
        if flow_type:
            qs = qs.filter(flow_type=flow_type)

        return qs

    @action(detail=False, methods=["get"])
    def active(self, request):
        """Get active (running/pending) sessions."""
        sessions = self.get_queryset().filter(
            status__in=["pending", "running"]
        )
        serializer = self.get_serializer(sessions, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def articles(self, request, pk=None):
        """Get articles for this session."""
        session = self.get_object()
        articles = session.news_articles.all()[:100]
        serializer = NewsArticleListSerializer(articles, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def posts(self, request, pk=None):
        """Get posts for this session."""
        session = self.get_object()
        posts = session.social_posts.select_related("signal").all()[:100]
        serializer = SocialPostListSerializer(posts, many=True)
        return Response(serializer.data)

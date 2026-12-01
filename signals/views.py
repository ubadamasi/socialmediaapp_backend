"""
Views for the signals app.

Provides API endpoints for Signal resources.
"""
import logging

from django.conf import settings
from django.db.models import Q, Count
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from common.params import uuid_param
from core.enums import SignalStatus
from signals.models import Signal
from signals.serializers import (
    SignalListSerializer,
    SignalDetailSerializer,
    RelatedSignalSerializer,
    SignalEnrichmentRequestSerializer,
)
from listening.serializers import SocialPostListSerializer
from users.mixins import ModulePermissionMixin, ModuleActionMixin
from users.permissions import HasModulePermission

logger = logging.getLogger(__name__)


class SignalViewSet(ModulePermissionMixin, ModuleActionMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for signals.

    Provides list, retrieve, and related signal capabilities.

    Permissions:
    - view: Viewer+
    - enrich: Analyst+
    - archive/activate: Operator+
    """

    queryset = Signal.objects.select_related(
        "listening_session",
        "created_by",
    ).all()
    permission_classes = [IsAuthenticated, HasModulePermission]
    permission_module = "signals"
    permission_action_map = {
        "list": "view",
        "retrieve": "view",
        "active": "view",
        "posts": "view",
        "related": "view",
        "stats": "view",
        "enrich": "enrich",
        "archive": "archive",
        "activate": "activate",
    }

    def get_serializer_class(self):
        if self.action == "list":
            return SignalListSerializer
        if self.action == "related":
            return RelatedSignalSerializer
        return SignalDetailSerializer

    def get_queryset(self):
        """Apply filters based on query parameters."""
        qs = super().get_queryset()

        # Filter by status
        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)

        # Filter by source
        source = self.request.query_params.get("source")
        if source:
            qs = qs.filter(source=source)

        # Search in keyword/hashtag
        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(
                Q(keyword__icontains=search) | Q(hashtag__icontains=search)
            )

        # Filter by session
        session_id = uuid_param(self.request.query_params, "session_id")   # 400 when not a UUID (common.params)
        if session_id:
            qs = qs.filter(listening_session_id=session_id)

        # Filter by minimum relevance score
        min_relevance = self.request.query_params.get("min_relevance")
        if min_relevance:
            try:
                qs = qs.filter(relevance_score__gte=float(min_relevance))
            except ValueError:
                pass

        return qs

    @action(detail=False, methods=["get"])
    def active(self, request):
        """Get active signals only."""
        signals = self.get_queryset().filter(status=SignalStatus.ACTIVE.value)
        page = self.paginate_queryset(signals)
        if page is not None:
            serializer = SignalListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = SignalListSerializer(signals, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def posts(self, request, pk=None):
        """Get posts associated with this signal."""
        signal = self.get_object()
        posts = signal.social_posts.select_related("listening_session").all()

        # Apply pagination
        page = self.paginate_queryset(posts)
        if page is not None:
            serializer = SocialPostListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = SocialPostListSerializer(posts, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def related(self, request, pk=None):
        """Get signals related to this one."""
        signal = self.get_object()
        related_signals = self._find_related_signals(signal)

        serializer = RelatedSignalSerializer(related_signals, many=True)
        return Response(serializer.data)

    def _find_related_signals(self, signal, limit=10):
        """
        Find signals related to the given signal.

        Relationships are based on:
        1. Same session (highest priority)
        2. Similar keywords
        3. Shared hashtags
        """
        related = []
        seen_ids = {signal.id}

        # 1. Same session signals
        if signal.listening_session_id:
            session_signals = Signal.objects.filter(
                listening_session_id=signal.listening_session_id,
                status=SignalStatus.ACTIVE.value,
            ).exclude(id=signal.id)[:5]

            for s in session_signals:
                if s.id not in seen_ids:
                    s.similarity_reason = "Same session"
                    related.append(s)
                    seen_ids.add(s.id)

        # 2. Similar keywords (word overlap)
        keywords = signal.keyword.lower().split()
        if keywords:
            keyword_q = Q()
            for kw in keywords:
                if len(kw) > 2:  # Skip short words
                    keyword_q |= Q(keyword__icontains=kw)

            if keyword_q:
                similar_signals = Signal.objects.filter(
                    keyword_q,
                    status=SignalStatus.ACTIVE.value,
                ).exclude(id__in=seen_ids)[:5]

                for s in similar_signals:
                    if s.id not in seen_ids:
                        s.similarity_reason = "Similar keyword"
                        related.append(s)
                        seen_ids.add(s.id)

        # 3. Shared hashtag
        if signal.hashtag:
            hashtag_signals = Signal.objects.filter(
                hashtag__iexact=signal.hashtag,
                status=SignalStatus.ACTIVE.value,
            ).exclude(id__in=seen_ids)[:3]

            for s in hashtag_signals:
                if s.id not in seen_ids:
                    s.similarity_reason = "Same hashtag"
                    related.append(s)
                    seen_ids.add(s.id)

        return related[:limit]

    @action(detail=True, methods=["post"])
    def enrich(self, request, pk=None):
        """
        Trigger enrichment for posts associated with this signal.

        This queues an async task to scrape profiles and threads.
        Requires: Analyst role or higher.
        """
        self.check_action_permission("enrich")
        signal = self.get_object()

        # Author profiling stays off platform-wide until the DPIA approves it (settings.ENRICHMENT_ENABLED)
        if not getattr(settings, "ENRICHMENT_ENABLED", False):
            return Response(
                {"error": "Author enrichment is switched off on this platform until the data protection impact "
                          "assessment approves it.", "code": "enrichment_disabled"},
                status=status.HTTP_409_CONFLICT,
            )

        serializer = SignalEnrichmentRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        config = serializer.validated_data

        # Get posts that can be enriched
        posts = signal.social_posts.filter(
            platform__in=config.get("platforms", ["twitter", "instagram"])
        ).select_related("listening_session")

        if not posts.exists():
            return Response(
                {"error": "No posts available for enrichment"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Queue enrichment task
        try:
            from django_q.tasks import async_task

            task_id = async_task(
                "signals.tasks.enrich_signal_posts",
                str(signal.id),
                config,
                task_name=f"enrich_signal_{signal.id}",
            )

            logger.info(f"Queued enrichment for signal {signal.id}: {task_id}")

            return Response({
                "message": "Enrichment task queued",
                "task_id": task_id,
                "signal_id": str(signal.id),
                "post_count": posts.count(),
                "config": config,
            })

        except ImportError:
            # Django-Q2 not available - return info about what would be enriched
            logger.warning("Django-Q2 not available for async enrichment")
            return Response({
                "message": "Enrichment would process these posts (async not available)",
                "signal_id": str(signal.id),
                "post_count": posts.count(),
                "config": config,
            })

        except Exception as e:
            logger.error(f"Failed to queue enrichment: {e}")
            return Response(
                {"error": f"Failed to queue enrichment: {e}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        """
        Archive this signal.
        Requires: Operator role or higher.
        """
        self.check_action_permission("archive")
        signal = self.get_object()
        signal.archive()
        return Response({
            "message": "Signal archived",
            "signal_id": str(signal.id),
            "status": signal.status,
        })

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        """
        Activate (unarchive) this signal.
        Requires: Operator role or higher.
        """
        self.check_action_permission("activate")
        signal = self.get_object()
        signal.status = SignalStatus.ACTIVE.value
        signal.save(update_fields=["status", "updated_at"])
        return Response({
            "message": "Signal activated",
            "signal_id": str(signal.id),
            "status": signal.status,
        })

    @action(detail=False, methods=["get"])
    def stats(self, request):
        """Get signal statistics."""
        qs = self.get_queryset()

        total = qs.count()
        by_status = dict(
            qs.values("status").annotate(count=Count("id")).values_list("status", "count")
        )
        by_source = dict(
            qs.values("source").annotate(count=Count("id")).values_list("source", "count")
        )
        by_sentiment = dict(
            qs.exclude(sentiment__isnull=True)
            .exclude(sentiment="")
            .values("sentiment")
            .annotate(count=Count("id"))
            .values_list("sentiment", "count")
        )

        # Average relevance score
        from django.db.models import Avg
        avg_relevance = qs.aggregate(avg=Avg("relevance_score"))["avg"] or 0

        # Average sentiment confidence for signals with sentiment
        avg_sentiment_confidence = (
            qs.exclude(sentiment_confidence__isnull=True)
            .aggregate(avg=Avg("sentiment_confidence"))["avg"] or 0
        )

        return Response({
            "total": total,
            "by_status": by_status,
            "by_source": by_source,
            "by_sentiment": by_sentiment,
            "average_relevance_score": round(avg_relevance, 3),
            "average_sentiment_confidence": round(avg_sentiment_confidence, 3),
        })

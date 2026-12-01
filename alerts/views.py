"""
Views for the alerts API.

Two viewsets:
- AlertViewSet:        read + lifecycle actions (acknowledge / resolve / dismiss)
- KeywordWatchlistViewSet: org-wide CRUD on keyword rules

Both follow the project's standard RBAC pattern (`ModulePermissionMixin`
+ `ModuleActionMixin`). Neither uses `OwnerFilterMixin` — alerts and
watchlists are org-wide.
"""
import logging

from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from alerts.models import Alert, ContentFlag, KeywordWatchlist
from alerts.serializers import (
    AlertDetailSerializer,
    AlertListSerializer,
    AlertResolveSerializer,
    ContentFlagSerializer,
    KeywordWatchlistListSerializer,
    KeywordWatchlistSerializer,
)
from common.params import date_param, uuid_param
from core.enums import AlertStatus, SeverityBand
from users.mixins import ModuleActionMixin, ModulePermissionMixin
from users.permissions import HasModulePermission

logger = logging.getLogger(__name__)


class AlertViewSet(
    ModulePermissionMixin,
    ModuleActionMixin,
    viewsets.ReadOnlyModelViewSet,
):
    """
    Read-only listing/detail of alerts plus lifecycle actions.

    Permissions:
    - view:                Viewer+
    - acknowledge_alert:   Analyst+
    - resolve_alert:       Analyst+
    - dismiss_alert:       Analyst+
    """

    queryset = Alert.objects.select_related("signal", "listening_session").all()
    permission_classes = [IsAuthenticated, HasModulePermission]
    permission_module = "alerts"
    permission_action_map = {
        "list": "view",
        "retrieve": "view",
        "flags": "view",
        "stats": "view",
        "acknowledge": "acknowledge_alert",
        "resolve": "resolve_alert",
        "dismiss": "dismiss_alert",
    }

    def get_serializer_class(self):
        if self.action == "list":
            return AlertListSerializer
        return AlertDetailSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        params = self.request.query_params

        if (status_param := params.get("status")):
            qs = qs.filter(status=status_param)
        if (flag_type := params.get("flag_type")):
            qs = qs.filter(flag_type=flag_type)
        # Parameters of the wrong form are answered with 400 (common.params)
        if (signal_id := uuid_param(params, "signal")):
            qs = qs.filter(signal_id=signal_id)
        if (session_id := uuid_param(params, "listening_session")):
            qs = qs.filter(listening_session_id=session_id)
        if (sev := params.get("severity__gte")):
            try:
                qs = qs.filter(severity__gte=int(sev))
            except ValueError:
                pass
        if (bucket := date_param(params, "bucket_date")):
            qs = qs.filter(bucket_date=bucket)
        return qs

    @action(detail=True, methods=["post"])
    def acknowledge(self, request, pk=None):
        """Mark the alert as acknowledged by the current user."""
        self.check_action_permission("acknowledge_alert")
        alert = self.get_object()
        if alert.status != AlertStatus.NEW.value:
            return Response(
                {"detail": f"Alert is not in 'new' status (current: {alert.status})"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        alert.status = AlertStatus.ACKNOWLEDGED.value
        alert.acknowledged_by = request.user
        alert.acknowledged_at = timezone.now()
        alert.save(update_fields=["status", "acknowledged_by", "acknowledged_at", "updated_at"])
        return Response(AlertDetailSerializer(alert).data)

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        """Mark the alert as resolved with an optional note."""
        self.check_action_permission("resolve_alert")
        alert = self.get_object()
        serializer = AlertResolveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if alert.status == AlertStatus.RESOLVED.value:
            return Response(
                {"detail": "Alert is already resolved"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        alert.status = AlertStatus.RESOLVED.value
        alert.resolved_by = request.user
        alert.resolved_at = timezone.now()
        alert.resolution_note = serializer.validated_data.get("note", "")
        alert.save(update_fields=[
            "status", "resolved_by", "resolved_at", "resolution_note", "updated_at",
        ])
        return Response(AlertDetailSerializer(alert).data)

    @action(detail=True, methods=["post"])
    def dismiss(self, request, pk=None):
        """Dismiss the alert as not actionable."""
        self.check_action_permission("dismiss_alert")
        alert = self.get_object()
        if alert.status == AlertStatus.DISMISSED.value:
            return Response(
                {"detail": "Alert is already dismissed"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        alert.status = AlertStatus.DISMISSED.value
        alert.save(update_fields=["status", "updated_at"])
        return Response(AlertDetailSerializer(alert).data)

    @action(detail=True, methods=["get"])
    def flags(self, request, pk=None):
        """Paginated list of underlying ContentFlag rows for this alert."""
        alert = self.get_object()
        flags_qs = (
            alert.flags.select_related("post", "watchlist").order_by("-severity", "-created_at")
        )
        page = self.paginate_queryset(flags_qs)
        serializer = ContentFlagSerializer(page or flags_qs, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        """Aggregate counts by status, severity band, and flag type."""
        from django.db.models import Count

        qs = Alert.objects.all()
        by_status = dict(qs.values_list("status").annotate(c=Count("id")))
        by_flag_type = dict(qs.values_list("flag_type").annotate(c=Count("id")))

        bands = {b.value: 0 for b in SeverityBand}
        for sev in qs.values_list("severity", flat=True):
            bands[SeverityBand.from_score(sev).value] += 1

        return Response({
            "total": qs.count(),
            "by_status": by_status,
            "by_severity_band": bands,
            "by_flag_type": by_flag_type,
        })


class KeywordWatchlistViewSet(
    ModulePermissionMixin,
    ModuleActionMixin,
    viewsets.ModelViewSet,
):
    """
    CRUD on KeywordWatchlist.

    Permissions:
    - view:               Viewer+
    - manage_watchlist:   Operator+ (create / update / delete)
    """

    queryset = KeywordWatchlist.objects.select_related("created_by").all()
    permission_classes = [IsAuthenticated, HasModulePermission]
    permission_module = "alerts"
    permission_action_map = {
        "list": "view",
        "retrieve": "view",
        "create": "manage_watchlist",
        "update": "manage_watchlist",
        "partial_update": "manage_watchlist",
        "destroy": "manage_watchlist",
    }

    def get_serializer_class(self):
        if self.action == "list":
            return KeywordWatchlistListSerializer
        return KeywordWatchlistSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

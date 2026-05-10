"""
Views for flow execution API.
"""
import logging

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.enums import RoleLevel
from flows.engine import FlowStateManager
from flows.models import FlowExecution, FlowSchedule
from flows.serializers import (
    FlowExecutionListSerializer,
    FlowExecutionSerializer,
    FlowInitiationSerializer,
    FlowScheduleListSerializer,
    FlowScheduleSerializer,
    FlowTerminateSerializer,
    ProgressAnalysisSerializer,
    ProgressEnrichmentSerializer,
    ProgressNewsArticleSerializer,
    ProgressPostSerializer,
    ProgressSignalSerializer,
)
from flows.services import initiate_flow_execution
from users.mixins import ModuleActionMixin, ModulePermissionMixin, OwnerFilterMixin
from users.permissions import HasModulePermission

logger = logging.getLogger(__name__)


class FlowExecutionViewSet(
    ModulePermissionMixin,
    OwnerFilterMixin,
    ModuleActionMixin,
    viewsets.ReadOnlyModelViewSet
):
    """
    ViewSet for managing flow executions.

    Provides endpoints for initiating, monitoring, and cancelling flows.

    Permissions:
    - view: Viewer+
    - initiate_flow: Operator+
    - cancel_flow: Operator+
    """

    queryset = FlowExecution.objects.select_related(
        "listening_session",
        "initiated_by",
    ).all()
    permission_classes = [IsAuthenticated, HasModulePermission]
    permission_module = "flows"
    permission_action_map = {
        "list": "view",
        "retrieve": "view",
        "progress": "view",
        "statistics": "view",
        "initiate": "initiate_flow",
        "terminate": "cancel_flow",
    }
    owner_field = "initiated_by"
    owner_filter_level = RoleLevel.ADMINISTRATOR

    def get_serializer_class(self):
        if self.action == "list":
            return FlowExecutionListSerializer
        return FlowExecutionSerializer

    @action(detail=False, methods=["post"])
    def initiate(self, request):
        """
        Initiate a new Sentinel flow.

        Creates a listening session and starts the flow execution.
        Requires: Operator role or higher.
        """
        self.check_action_permission("initiate_flow")
        serializer = FlowInitiationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        flow_type = data.get("flow_type")

        config = {
            "news_categories": data.get("news_categories", []),
            "news_keywords": data.get("news_keywords", []),
            "keywords": data.get("keywords", []),
            "hashtags": data.get("hashtags", []),
            "platforms": data.get("platforms", ["twitter", "instagram"]),
            "country": data.get("country", "ng"),
            "max_news_articles": data.get("max_news_articles", 50),
            "max_posts_per_keyword": data.get("max_posts_per_keyword", 100),
            "enable_enrichment": data.get("enable_enrichment", True),
        }

        try:
            flow_execution = initiate_flow_execution(
                name=data.get("name"),
                description=data.get("description", ""),
                flow_type=flow_type,
                config=config,
                user=request.user,
            )
        except ValueError as e:
            return Response(
                {"errors": [str(e)]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as e:
            logger.error(f"Failed to initiate flow: {e}")
            return Response(
                {"error": f"Failed to start flow: {e}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            FlowExecutionSerializer(flow_execution).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def terminate(self, request, pk=None):
        """
        Terminate a running or pending flow execution.

        Unlike cancel (which only updates status), terminate also:
        - Removes the queued Django-Q2 task if still pending.
        - Signals the flow engine to stop at the next step boundary
          if currently running.
        - Records the termination reason.

        Requires: Operator role or higher.
        """
        self.check_action_permission("cancel_flow")
        flow_execution = self.get_object()

        serializer = FlowTerminateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Check if termination is possible
        can_cancel, reason = FlowStateManager.can_cancel(flow_execution)
        if not can_cancel:
            return Response(
                {"error": reason},
                status=status.HTTP_400_BAD_REQUEST,
            )

        termination_reason = serializer.validated_data.get("reason", "Terminated by user")

        # Terminate the flow (updates DB + removes Q2 task)
        result = FlowStateManager.terminate_flow(flow_execution, termination_reason)

        logger.info(f"Flow {flow_execution.id} terminated: {termination_reason}")

        # Refresh from DB for serializer
        flow_execution.refresh_from_db()

        return Response({
            "flow": FlowExecutionSerializer(flow_execution).data,
            "termination": result,
        })

    @action(detail=True, methods=["get"])
    def progress(self, request, pk=None):
        """
        Get detailed progress information for a flow execution.

        Returns step-level progress plus real-time data collected so far:
        news articles, signals (with nested posts & sentiment), analysis
        results, and enrichment results — all linked through the session.
        """
        flow_execution = self.get_object()
        session = flow_execution.listening_session
        progress = FlowStateManager.get_progress_summary(flow_execution)

        # --- Counts --------------------------------------------------------
        progress["metrics"] = {
            "article_count": session.article_count,
            "post_count": session.post_count,
            "signal_count": session.signals.count(),
            "analysis_count": session.analysis_results.count(),
            "enrichment_count": session.enrichment_results.count(),
        }

        # --- News articles (newest first, cap 100) -------------------------
        articles = session.news_articles.order_by("-published_at")[:100]
        progress["news_articles"] = ProgressNewsArticleSerializer(
            articles, many=True
        ).data

        # --- Signals with nested posts & sentiment -------------------------
        signals = session.signals.prefetch_related(
            "social_posts",
        ).order_by("-created_at")
        progress["signals"] = ProgressSignalSerializer(
            signals, many=True
        ).data

        # --- Unlinked posts (posts without a signal) -----------------------
        unlinked_posts = session.social_posts.filter(
            signal__isnull=True,
        ).order_by("-published_at")[:50]
        progress["unlinked_posts"] = ProgressPostSerializer(
            unlinked_posts, many=True
        ).data

        # --- Analysis results ----------------------------------------------
        analyses = session.analysis_results.order_by("-created_at")
        progress["analysis"] = ProgressAnalysisSerializer(
            analyses, many=True
        ).data

        # --- Enrichment results --------------------------------------------
        enrichments = session.enrichment_results.order_by("-created_at")[:50]
        progress["enrichment"] = ProgressEnrichmentSerializer(
            enrichments, many=True
        ).data

        return Response(progress)

    @action(detail=False, methods=["get"])
    def statistics(self, request):
        """
        Get overall flow execution statistics.
        """
        stats = FlowStateManager.get_flow_statistics()
        stats["active_count"] = FlowStateManager.get_active_flows_count()
        return Response(stats)


class FlowScheduleViewSet(
    ModulePermissionMixin,
    OwnerFilterMixin,
    ModuleActionMixin,
    viewsets.ModelViewSet,
):
    """
    ViewSet for managing recurring flow schedules.

    Permissions (mirrors initiate_flow / cancel_flow scoping):
    - view: Viewer+
    - schedule_flow (create/update/resume/run_now): Operator+
    - cancel_schedule (delete/pause): Operator+
    """

    queryset = FlowSchedule.objects.select_related("created_by").all()
    permission_classes = [IsAuthenticated, HasModulePermission]
    permission_module = "flows"
    permission_action_map = {
        "list": "view",
        "retrieve": "view",
        "history": "view",
        "create": "schedule_flow",
        "update": "schedule_flow",
        "partial_update": "schedule_flow",
        "resume": "schedule_flow",
        "run_now": "schedule_flow",
        "destroy": "cancel_schedule",
        "pause": "cancel_schedule",
    }
    owner_field = "created_by"
    owner_filter_level = RoleLevel.ADMINISTRATOR

    def get_serializer_class(self):
        if self.action == "list":
            return FlowScheduleListSerializer
        return FlowScheduleSerializer

    def perform_create(self, serializer):
        schedule = serializer.save(created_by=self.request.user)
        schedule.sync_q_schedule()

    def perform_update(self, serializer):
        cadence_fields = {"frequency", "time_of_day", "day_of_week", "day_of_month", "is_active"}
        changed = set(serializer.validated_data.keys())
        schedule = serializer.save()
        if cadence_fields & changed:
            schedule.sync_q_schedule()

    @action(detail=True, methods=["post"])
    def pause(self, request, pk=None):
        """Pause the schedule. Removes the paired django_q row; row preserved for history."""
        self.check_action_permission("cancel_schedule")
        schedule = self.get_object()
        if not schedule.is_active:
            return Response(
                {"detail": "Schedule is already paused"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        schedule.is_active = False
        schedule.save(update_fields=["is_active", "updated_at"])
        schedule.remove_q_schedule()
        return Response(FlowScheduleSerializer(schedule).data)

    @action(detail=True, methods=["post"])
    def resume(self, request, pk=None):
        """Resume a paused schedule. Recreates the paired django_q row with a fresh next_run."""
        self.check_action_permission("schedule_flow")
        schedule = self.get_object()
        if schedule.is_active:
            return Response(
                {"detail": "Schedule is already active"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        schedule.is_active = True
        schedule.save(update_fields=["is_active", "updated_at"])
        schedule.sync_q_schedule()
        return Response(FlowScheduleSerializer(schedule).data)

    @action(detail=True, methods=["post"])
    def run_now(self, request, pk=None):
        """Trigger an immediate one-off fire of the schedule, independent of cadence."""
        self.check_action_permission("schedule_flow")
        schedule = self.get_object()
        from flows.tasks_runner import run_scheduled_flow

        result = run_scheduled_flow(str(schedule.id))
        return Response(result)

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        """Return paginated FlowExecutions triggered by this schedule."""
        schedule = self.get_object()
        executions = schedule.executions.select_related(
            "listening_session"
        ).order_by("-created_at")
        page = self.paginate_queryset(executions)
        serializer = FlowExecutionListSerializer(page or executions, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

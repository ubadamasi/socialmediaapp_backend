"""
Views for flow execution API.
"""
import logging

from django.db import transaction
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.enums import FlowType, FlowStatus, RoleLevel
from flows.models import FlowExecution
from flows.serializers import (
    FlowInitiationSerializer,
    FlowExecutionSerializer,
    FlowExecutionListSerializer,
    FlowTerminateSerializer,
    ProgressNewsArticleSerializer,
    ProgressPostSerializer,
    ProgressSignalSerializer,
    ProgressAnalysisSerializer,
    ProgressEnrichmentSerializer,
)
from flows.engine import AutonomousSentinelFlow, DirectedSentinelFlow, FlowStateManager
from flows.engine.base import FlowContext
from listening.models import ListeningSession
from users.mixins import ModulePermissionMixin, OwnerFilterMixin, ModuleActionMixin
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

        # Build configuration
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

        # Determine flow class
        if flow_type == FlowType.AUTONOMOUS.value:
            flow_class = AutonomousSentinelFlow
        else:
            flow_class = DirectedSentinelFlow

        flow = flow_class()

        with transaction.atomic():
            # Create listening session
            session = ListeningSession.objects.create(
                name=data.get("name"),
                description=data.get("description", ""),
                flow_type=flow_type,
                status=FlowStatus.PENDING.value,
                config=config,
                created_by=request.user,
            )

            # Create flow execution
            flow_execution = FlowExecution.objects.create(
                flow_type=flow_type,
                listening_session=session,
                initiated_by=request.user,
                status=FlowStatus.PENDING.value,
                total_steps=flow.step_count,
                config=config,
            )

        # Create flow context
        context = FlowContext(
            flow_execution_id=str(flow_execution.id),
            listening_session_id=str(session.id),
            user_id=str(request.user.id),
            config=config,
        )

        # Validate context
        validation_errors = flow.validate_context(context)
        if validation_errors:
            # Cleanup on validation failure
            flow_execution.delete()
            session.delete()
            return Response(
                {"errors": validation_errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Queue async execution with Django-Q2
        try:
            from django_q.tasks import async_task

            task_id = async_task(
                "flows.tasks_runner.execute_flow",
                str(flow_execution.id),
                flow_type,
                task_name=f"flow_{flow_execution.id}",
            )

            flow_execution.task_id = task_id
            flow_execution.save(update_fields=["task_id"])

            logger.info(f"Flow {flow_execution.id} queued with task {task_id}")

        except ImportError:
            # Django-Q2 not available, execute synchronously (for development)
            logger.warning("Django-Q2 not available, executing synchronously")
            from flows.tasks_runner import execute_flow
            execute_flow(str(flow_execution.id), flow_type)

        except Exception as e:
            logger.error(f"Failed to queue flow execution: {e}")
            flow_execution.fail(f"Failed to queue execution: {e}")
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

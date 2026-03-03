"""
Flow state management.

Handles state persistence and recovery for flow executions.
"""
import logging
from typing import TYPE_CHECKING

from django.utils import timezone

from core.enums import FlowStatus

if TYPE_CHECKING:
    from flows.models import FlowExecution
    from listening.models import ListeningSession

logger = logging.getLogger(__name__)


class FlowStateManager:
    """
    Manages the state of flow executions.

    Provides utilities for checking, updating, and recovering flow state.
    """

    @staticmethod
    def can_initiate(listening_session: "ListeningSession") -> tuple[bool, str]:
        """
        Check if a new flow can be initiated for a listening session.

        Returns:
            Tuple of (can_initiate, reason)
        """
        # Check if session already has an active flow
        if hasattr(listening_session, 'flow_execution'):
            flow = listening_session.flow_execution
            if flow.status in [FlowStatus.PENDING.value, FlowStatus.RUNNING.value]:
                return False, f"Session already has an active flow in status: {flow.status}"

        # Check session status
        if listening_session.status == FlowStatus.RUNNING.value:
            return False, "Session is already running"

        if listening_session.status == FlowStatus.COMPLETED.value:
            return False, "Session has already completed"

        return True, "Flow can be initiated"

    @staticmethod
    def can_cancel(flow_execution: "FlowExecution") -> tuple[bool, str]:
        """
        Check if a flow execution can be cancelled.

        Returns:
            Tuple of (can_cancel, reason)
        """
        if flow_execution.status not in [FlowStatus.PENDING.value, FlowStatus.RUNNING.value]:
            return False, f"Flow is in terminal state: {flow_execution.status}"

        return True, "Flow can be cancelled"

    @staticmethod
    def get_progress_summary(flow_execution: "FlowExecution") -> dict:
        """
        Get a summary of flow execution progress.

        Returns:
            Dictionary with progress information including step timestamps.
        """
        completed_steps = flow_execution.completed_steps or []

        return {
            "status": flow_execution.status,
            "flow_type": flow_execution.flow_type,
            "current_step": flow_execution.current_step,
            "completed_steps": completed_steps,
            "progress_percentage": flow_execution.progress_percentage,
            "total_steps": flow_execution.total_steps,
            "started_at": flow_execution.started_at.isoformat() if flow_execution.started_at else None,
            "completed_at": flow_execution.completed_at.isoformat() if flow_execution.completed_at else None,
            "duration_seconds": flow_execution.duration_seconds,
            "error_message": flow_execution.error_message if flow_execution.error_message else None,
            "error_step": flow_execution.error_step if flow_execution.error_step else None,
        }

    @staticmethod
    def cleanup_stale_executions(timeout_hours: int = 24) -> int:
        """
        Clean up flow executions that have been running too long.

        Args:
            timeout_hours: Hours after which running flows are considered stale

        Returns:
            Number of cleaned up executions
        """
        from flows.models import FlowExecution

        cutoff_time = timezone.now() - timezone.timedelta(hours=timeout_hours)

        stale_executions = FlowExecution.objects.filter(
            status=FlowStatus.RUNNING.value,
            started_at__lt=cutoff_time,
        )

        count = 0
        for execution in stale_executions:
            logger.warning(f"Marking stale flow execution as failed: {execution.id}")
            execution.fail(
                f"Execution timed out after {timeout_hours} hours",
                step=execution.current_step or "unknown"
            )
            count += 1

        return count

    @staticmethod
    def get_active_flows_count() -> int:
        """Get count of currently active flow executions."""
        from flows.models import FlowExecution

        return FlowExecution.objects.filter(
            status__in=[FlowStatus.PENDING.value, FlowStatus.RUNNING.value]
        ).count()

    @staticmethod
    def get_flow_statistics() -> dict:
        """
        Get statistics about flow executions.

        Returns:
            Dictionary with flow statistics
        """
        from django.db.models import Count, Q
        from flows.models import FlowExecution

        stats = FlowExecution.objects.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(status=FlowStatus.PENDING.value)),
            running=Count('id', filter=Q(status=FlowStatus.RUNNING.value)),
            completed=Count('id', filter=Q(status=FlowStatus.COMPLETED.value)),
            failed=Count('id', filter=Q(status=FlowStatus.FAILED.value)),
            cancelled=Count('id', filter=Q(status=FlowStatus.CANCELLED.value)),
        )

        return {
            "total": stats.get('total', 0),
            "by_status": {
                "pending": stats.get('pending', 0),
                "running": stats.get('running', 0),
                "completed": stats.get('completed', 0),
                "failed": stats.get('failed', 0),
                "cancelled": stats.get('cancelled', 0),
            },
        }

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
    def terminate_flow(flow_execution: "FlowExecution", reason: str = "Terminated by user") -> dict:
        """
        Terminate a running or pending flow execution.

        For pending tasks: removes the queued Django-Q2 OrmQ entry.
        For running tasks: marks the flow as cancelled so the engine
        stops at the next step boundary.

        Returns:
            Dictionary with termination details.
        """
        task_removed = False
        was_running = flow_execution.status == FlowStatus.RUNNING.value

        # Attempt to remove the queued Django-Q2 task
        if flow_execution.task_id:
            try:
                from django_q.models import OrmQ
                from django_q.signing import SignedPackage

                # OrmQ stores the task id inside the signed payload,
                # not as a direct column. Search all queued entries.
                deleted_count = 0
                for entry in OrmQ.objects.all():
                    try:
                        payload = SignedPackage.loads(entry.payload)
                        if payload.get("id") == flow_execution.task_id:
                            entry.delete()
                            deleted_count += 1
                            break
                    except Exception:
                        continue

                task_removed = deleted_count > 0
                if task_removed:
                    logger.info(
                        f"Removed queued task {flow_execution.task_id} "
                        f"for flow {flow_execution.id}"
                    )
            except ImportError:
                logger.debug("Django-Q2 not available, skipping task removal")
            except Exception as e:
                logger.warning(f"Failed to remove queued task: {e}")

        # Mark the flow as terminated
        flow_execution.terminate(reason)
        logger.info(f"Flow {flow_execution.id} terminated: {reason}")

        return {
            "terminated": True,
            "was_running": was_running,
            "task_removed": task_removed,
            "reason": reason,
            "terminated_at_step": flow_execution.error_step or None,
        }

    @staticmethod
    def is_terminated(flow_execution_id: str) -> bool:
        """
        Check whether a flow execution has been terminated / cancelled.

        Called by the flow engine between steps to detect an external
        termination request.
        """
        from flows.models import FlowExecution

        try:
            status = (
                FlowExecution.objects
                .filter(id=flow_execution_id)
                .values_list("status", flat=True)
                .first()
            )
            return status in (FlowStatus.CANCELLED.value, FlowStatus.FAILED.value)
        except Exception:
            return False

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
                step_name=execution.current_step or "unknown"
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

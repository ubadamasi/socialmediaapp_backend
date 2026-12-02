"""
Flow execution runner for Django-Q2.

This module provides the entry point for async flow execution.
"""
import logging

from django.utils import timezone

from common.exceptions import FlowExecutionError
from core.enums import FlowStatus, FlowType, OverlapPolicy
from flows.engine import AutonomousSentinelFlow, DirectedSentinelFlow
from flows.engine.base import FlowContext
from flows.models import FlowExecution

logger = logging.getLogger(__name__)


def execute_flow(flow_execution_id: str, flow_type: str) -> dict:
    """
    Execute a Sentinel flow.

    This is the main entry point for Django-Q2 async task execution.

    Args:
        flow_execution_id: UUID of the FlowExecution record
        flow_type: Type of flow to execute (autonomous or directed)

    Returns:
        Dictionary with execution summary
    """
    logger.info(f"Starting flow execution: {flow_execution_id}")

    try:
        # Get flow execution record
        flow_execution = FlowExecution.objects.select_related(
            "listening_session"
        ).get(id=flow_execution_id)

    except FlowExecution.DoesNotExist:
        logger.error(f"Flow execution not found: {flow_execution_id}")
        return {"error": f"Flow execution {flow_execution_id} not found"}

    # Guard against re-execution (Django-Q2 retry can re-queue while still running)
    if flow_execution.status not in (
        FlowStatus.PENDING.value,
    ):
        logger.warning(
            f"Flow {flow_execution_id} is already in status '{flow_execution.status}', "
            f"skipping duplicate execution"
        )
        return {
            "status": "skipped",
            "flow_execution_id": flow_execution_id,
            "reason": f"Flow already in status: {flow_execution.status}",
        }

    # Initialize the appropriate flow
    if flow_type == FlowType.AUTONOMOUS.value:
        flow = AutonomousSentinelFlow()
    elif flow_type == FlowType.DIRECTED.value:
        flow = DirectedSentinelFlow()
    else:
        error_msg = f"Unknown flow type: {flow_type}"
        logger.error(error_msg)
        flow_execution.fail(error_msg)
        return {"error": error_msg}

    # Create flow context
    context = FlowContext(
        flow_execution_id=str(flow_execution.id),
        listening_session_id=str(flow_execution.listening_session.id),
        user_id=str(flow_execution.initiated_by.id) if flow_execution.initiated_by else None,
        config=flow_execution.config or {},
    )

    try:
        # Execute the flow
        result_context = flow.execute(context)

        logger.info(f"Flow execution completed: {flow_execution_id}")

        return {
            "status": "completed",
            "flow_execution_id": flow_execution_id,
            "summary": result_context.to_dict(),
        }

    except FlowExecutionError as e:
        logger.exception(f"Flow execution failed: {e}")
        return {
            "status": "failed",
            "flow_execution_id": flow_execution_id,
            "error": str(e),
            "step": e.step,
        }

    except Exception as e:
        logger.exception(f"Unexpected error in flow execution: {e}")
        flow_execution.fail(str(e), step_name="unknown")
        return {
            "status": "failed",
            "flow_execution_id": flow_execution_id,
            "error": str(e),
        }


def run_scheduled_flow(flow_schedule_id: str) -> dict:
    """
    Trigger a single fire of a recurring FlowSchedule.

    Called by the django-q2 scheduler each time the schedule's cadence
    elapses. Short-lived: it only creates the session/execution rows and
    queues ``execute_flow`` as a separate async task, so the scheduler
    worker is free to pick up other ticks.
    """
    from flows.models import FlowSchedule
    from flows.services import initiate_flow_execution, normalise_news_settings, validate_flow_config

    logger.info(f"Scheduled fire for FlowSchedule {flow_schedule_id}")

    try:
        schedule = FlowSchedule.objects.get(id=flow_schedule_id)
    except FlowSchedule.DoesNotExist:
        logger.warning(f"FlowSchedule {flow_schedule_id} not found, skipping fire")
        return {"status": "skipped", "reason": "schedule_missing"}

    if not schedule.is_active:
        logger.info(f"FlowSchedule {schedule.id} is paused, skipping fire")
        return {"status": "skipped", "reason": "paused"}

    if schedule.overlap_policy == OverlapPolicy.SKIP_IF_RUNNING.value:
        active = schedule.executions.filter(
            status__in=[FlowStatus.PENDING.value, FlowStatus.RUNNING.value]
        ).exists()
        if active:
            logger.info(
                f"FlowSchedule {schedule.id} skipped: previous execution still active"
            )
            return {"status": "skipped", "reason": "overlap"}

    config_errors = validate_flow_config(schedule.flow_type, schedule.config)
    if config_errors:
        logger.error(
            f"FlowSchedule {schedule.id} config invalid: {config_errors}; skipping fire"
        )
        return {"status": "skipped", "reason": "invalid_config", "errors": config_errors}

    fired_at = timezone.now()
    run_name = f"{schedule.name} — {fired_at:%Y-%m-%d %H:%M UTC}"

    try:
        flow_execution = initiate_flow_execution(
            name=run_name,
            description=schedule.description,
            flow_type=schedule.flow_type,
            # Schedules saved by earlier versions may hold "NG" or a legacy category such as "business".
            config=normalise_news_settings(schedule.config),
            user=schedule.created_by,
            schedule=schedule,
        )
    except Exception as e:
        logger.exception(f"FlowSchedule {schedule.id} failed to initiate: {e}")
        return {"status": "failed", "error": str(e)}

    # Persist last_run_at and refresh next_run_at from the paired Q row
    type(schedule).objects.filter(pk=schedule.pk).update(last_run_at=fired_at)
    schedule.last_run_at = fired_at
    schedule.refresh_next_run_from_q()

    return {
        "status": "queued",
        "flow_schedule_id": str(schedule.id),
        "flow_execution_id": str(flow_execution.id),
    }

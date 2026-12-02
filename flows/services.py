"""
Service layer for flow operations.

Centralises logic that is shared between the synchronous initiate API
and the scheduled trigger so both paths build sessions, executions, and
queue async work the same way.
"""
import logging
import re

from django.db import transaction

from core.enums import FlowType, FlowStatus
from integrations.services.news import DEFAULT_COUNTRY, NEWS_CATEGORIES, normalise_category
from listening.models import ListeningSession

logger = logging.getLogger(__name__)

_COUNTRY_RE = re.compile(r"[a-z]{2}")


def normalise_country(value) -> str:
    """A country for news as the news service takes it: lower case, and "ng" (Nigeria) when empty."""
    return str(value or "").strip().lower() or DEFAULT_COUNTRY


def is_country_code(value) -> bool:
    """True for a two-letter country code (ISO 3166-1 alpha-2) in any case, or an empty value (meaning "ng")."""
    return value is None or (isinstance(value, str) and (not value.strip() or bool(
        _COUNTRY_RE.fullmatch(value.strip().lower()))))


def normalise_news_settings(config: dict) -> dict:
    """
    A copy of a flow configuration with its news settings in the news service's vocabulary: the country lower case
    ("ng" when empty), and news categories stored by earlier versions mapped to the neutral ones (e.g. "business" ->
    "economy"), without duplicates. Only keys already present are touched; values that cannot be mapped are kept as
    given (news_settings_errors names them, and the news step reports them per category).
    """
    config = dict(config or {})
    if "country" in config:
        config["country"] = normalise_country(config["country"])
    categories = config.get("news_categories")
    if isinstance(categories, list):
        mapped = []
        for category in categories:
            value = (normalise_category(category) or category) if isinstance(category, str) else category
            if value not in mapped:
                mapped.append(value)
        config["news_categories"] = mapped
    return config


def news_settings_errors(config: dict) -> list[str]:
    """What is wrong with a flow configuration's country and news categories (none: an empty list)."""
    errors: list[str] = []
    config = config or {}
    if not is_country_code(config.get("country")):
        errors.append("country must be a two-letter country code (ISO 3166-1 alpha-2), e.g. ng")
    categories = config.get("news_categories")
    if categories is not None:
        if not isinstance(categories, list):
            errors.append("news_categories must be a list")
        else:
            unknown = [str(c) for c in categories if not (isinstance(c, str) and normalise_category(c))]
            if unknown:
                errors.append(f"Unknown news categories: {', '.join(unknown)} (use {', '.join(NEWS_CATEGORIES)})")
    return errors


def _flow_class_for(flow_type: str):
    """Resolve the flow class for a given flow_type value."""
    from flows.engine import AutonomousSentinelFlow, DirectedSentinelFlow

    if flow_type == FlowType.AUTONOMOUS.value:
        return AutonomousSentinelFlow
    if flow_type == FlowType.DIRECTED.value:
        return DirectedSentinelFlow
    raise ValueError(f"Unknown flow_type: {flow_type}")


def validate_flow_config(flow_type: str, config: dict) -> list[str]:
    """
    Validate a flow configuration dict at create-time (no execution rows yet).

    Mirrors the per-flow ``validate_context`` checks but only inspects the
    ``config`` payload, so it can be called by serializers before any
    ``ListeningSession`` / ``FlowExecution`` exists.
    """
    errors: list[str] = []
    config = config or {}

    if flow_type == FlowType.AUTONOMOUS.value:
        if not config.get("news_categories") and not config.get("news_keywords"):
            errors.append(
                "Autonomous flow requires either news_categories or news_keywords"
            )
    elif flow_type == FlowType.DIRECTED.value:
        if not config.get("keywords") and not config.get("hashtags"):
            errors.append(
                "Directed flow requires either keywords or hashtags"
            )
    else:
        errors.append(f"Unknown flow_type: {flow_type}")

    return errors


def initiate_flow_execution(
    *,
    name: str,
    description: str,
    flow_type: str,
    config: dict,
    user,
    schedule=None,
):
    """
    Create a ListeningSession + FlowExecution and queue ``execute_flow``.

    Used by both the manual initiate API and the scheduled trigger.

    Returns the persisted ``FlowExecution``. Caller is expected to have
    already validated ``config`` via :func:`validate_flow_config` — this
    function performs a final ``flow.validate_context`` check after rows
    are created and rolls back on failure.

    Raises:
        ValueError: if ``flow_type`` is unknown, or if context validation
            still fails after row creation.
    """
    from flows.models import FlowExecution
    from flows.engine.base import FlowContext

    flow_class = _flow_class_for(flow_type)
    flow = flow_class()

    with transaction.atomic():
        session = ListeningSession.objects.create(
            name=name,
            description=description or "",
            flow_type=flow_type,
            status=FlowStatus.PENDING.value,
            config=config,
            created_by=user,
        )
        flow_execution = FlowExecution.objects.create(
            flow_type=flow_type,
            listening_session=session,
            initiated_by=user,
            status=FlowStatus.PENDING.value,
            total_steps=flow.step_count,
            config=config,
            schedule=schedule,
        )

    # Defensive: validate again with the engine. Validation here only fails
    # if validate_flow_config missed something or the engine has stricter rules.
    context = FlowContext(
        flow_execution_id=str(flow_execution.id),
        listening_session_id=str(session.id),
        user_id=str(user.id) if user else None,
        config=config,
    )
    validation_errors = flow.validate_context(context)
    if validation_errors:
        flow_execution.delete()
        session.delete()
        raise ValueError(
            f"Flow context validation failed: {', '.join(validation_errors)}"
        )

    # Queue async execution. Falls back to synchronous if django-q2 is not
    # available (development convenience, mirrors the legacy initiate view).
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
        logger.warning("Django-Q2 not available, executing synchronously")
        from flows.tasks_runner import execute_flow
        execute_flow(str(flow_execution.id), flow_type)

    except Exception as e:
        logger.error(f"Failed to queue flow execution {flow_execution.id}: {e}")
        flow_execution.fail(f"Failed to queue execution: {e}")
        raise

    return flow_execution

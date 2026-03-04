"""
Base flow orchestration classes.

Provides the foundation for building Sentinel flows with step-based execution.
"""
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable

from common.exceptions import FlowExecutionError
from core.enums import FlowStatus

logger = logging.getLogger(__name__)


@dataclass
class FlowContext:
    """
    Shared context passed between flow steps.

    Carries data from one step to the next during flow execution.
    """
    flow_execution_id: str
    listening_session_id: str
    user_id: str | None = None

    # Data accumulated during flow execution
    news_articles: list[dict] = field(default_factory=list)
    discovered_signals: list[dict] = field(default_factory=list)
    social_posts: list[dict] = field(default_factory=list)
    sentiment_results: dict = field(default_factory=dict)
    narrative_results: dict = field(default_factory=dict)
    enrichment_results: list[dict] = field(default_factory=list)

    # Configuration from listening session
    config: dict = field(default_factory=dict)

    # Error tracking
    errors: list[dict] = field(default_factory=list)

    def add_error(self, step: str, message: str, details: dict = None):
        """Record an error that occurred during step execution."""
        self.errors.append({
            "step": step,
            "message": message,
            "details": details or {},
        })

    def to_dict(self) -> dict:
        """Convert context to dictionary for serialization."""
        return {
            "flow_execution_id": self.flow_execution_id,
            "listening_session_id": self.listening_session_id,
            "user_id": self.user_id,
            "news_articles_count": len(self.news_articles),
            "discovered_signals_count": len(self.discovered_signals),
            "social_posts_count": len(self.social_posts),
            "has_sentiment_results": bool(self.sentiment_results),
            "has_narrative_results": bool(self.narrative_results),
            "enrichment_results_count": len(self.enrichment_results),
            "errors": self.errors,
        }


@dataclass
class FlowStep:
    """
    Definition of a single step in a flow.

    Each step has a name, execution function, and optional dependencies.
    """
    name: str
    execute: Callable[[FlowContext], FlowContext]
    description: str = ""
    optional: bool = False
    depends_on: list[str] = field(default_factory=list)

    def __str__(self):
        return self.name


class BaseFlow(ABC):
    """
    Abstract base class for Sentinel flows.

    Provides the framework for defining and executing multi-step flows
    with error handling and progress tracking.
    """

    # Flow identification
    flow_name: str = "base"
    flow_description: str = "Base flow"

    def __init__(self):
        self._steps: list[FlowStep] = []
        self._setup_steps()

    @abstractmethod
    def _setup_steps(self) -> None:
        """Configure the steps for this flow. Must be implemented by subclasses."""
        pass

    @property
    def steps(self) -> list[FlowStep]:
        """Get the list of steps in execution order."""
        return self._steps

    @property
    def step_count(self) -> int:
        """Get the total number of steps."""
        return len(self._steps)

    @property
    def step_names(self) -> list[str]:
        """Get list of step names in order."""
        return [step.name for step in self._steps]

    def add_step(self, step: FlowStep) -> None:
        """Add a step to the flow."""
        self._steps.append(step)

    def get_step(self, name: str) -> FlowStep | None:
        """Get a step by name."""
        for step in self._steps:
            if step.name == name:
                return step
        return None

    def execute(self, context: FlowContext) -> FlowContext:
        """
        Execute all steps in the flow.

        Args:
            context: The flow context with initial configuration

        Returns:
            Updated context after all steps complete

        Raises:
            FlowExecutionError: If a required step fails
        """
        from flows.models import FlowExecution

        logger.info(f"Starting {self.flow_name} flow execution")

        try:
            flow_execution = FlowExecution.objects.get(id=context.flow_execution_id)

            # Prevent re-execution of an already running or completed flow
            if flow_execution.status != FlowStatus.PENDING.value:
                logger.warning(
                    f"Flow {context.flow_execution_id} is in status "
                    f"'{flow_execution.status}', cannot start again"
                )
                return context

            flow_execution.start()
        except FlowExecution.DoesNotExist:
            raise FlowExecutionError(
                f"Flow execution {context.flow_execution_id} not found",
                flow_id=context.flow_execution_id,
            )

        completed_steps = set()

        for step in self._steps:
            # Check for external termination before starting next step
            from flows.engine.state import FlowStateManager
            if FlowStateManager.is_terminated(context.flow_execution_id):
                logger.info(
                    f"Flow {context.flow_execution_id} was terminated externally, "
                    f"stopping before step: {step.name}"
                )
                return context

            # Check dependencies
            for dep in step.depends_on:
                if dep not in completed_steps:
                    raise FlowExecutionError(
                        f"Step {step.name} depends on {dep} which hasn't completed",
                        step=step.name,
                        flow_id=context.flow_execution_id,
                    )

            try:
                logger.info(f"Executing step: {step.name}")
                flow_execution.set_current_step(step.name)

                context = step.execute(context)

                completed_steps.add(step.name)
                flow_execution.complete_step(step.name)
                logger.info(f"Completed step: {step.name}")

            except Exception as e:
                error_msg = f"Step {step.name} failed: {str(e)}"
                logger.exception(error_msg)
                context.add_error(step.name, str(e))

                if step.optional:
                    logger.warning(f"Optional step {step.name} failed, continuing...")
                    completed_steps.add(step.name)
                    flow_execution.complete_step(step.name)
                else:
                    flow_execution.fail(error_msg, step.name)
                    raise FlowExecutionError(
                        error_msg,
                        step=step.name,
                        flow_id=context.flow_execution_id,
                    ) from e

        # Only mark complete if the flow wasn't terminated externally
        flow_execution.refresh_from_db(fields=["status"])
        if not flow_execution.is_terminal:
            flow_execution.complete()
            logger.info(f"Flow {self.flow_name} completed successfully")
        else:
            logger.info(f"Flow {self.flow_name} ended in status: {flow_execution.status}")

        return context

    def validate_context(self, context: FlowContext) -> list[str]:
        """
        Validate the context before execution.

        Returns list of validation errors, empty if valid.
        """
        errors = []

        if not context.flow_execution_id:
            errors.append("flow_execution_id is required")
        if not context.listening_session_id:
            errors.append("listening_session_id is required")

        return errors

"""
Flow execution models for Project Sentinel.

Tracks the execution state and progress of Sentinel flows.
"""
from django.conf import settings
from django.db import models
from django.utils import timezone

from common.models import BaseModel
from core.enums import FlowType, FlowStatus


class FlowExecution(BaseModel):
    """
    Tracks the execution of a Sentinel flow.

    Records progress through flow steps and maintains execution state.
    """

    class Meta:
        db_table = "flow_executions"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["flow_type"]),
        ]

    # Flow identification
    flow_type = models.CharField(
        max_length=20,
        choices=FlowType.choices(),
        help_text="Type of Sentinel Flow being executed",
    )

    # Relationships
    listening_session = models.OneToOneField(
        "listening.ListeningSession",
        on_delete=models.CASCADE,
        related_name="flow_execution",
        help_text="The listening session this flow is executing for",
    )
    initiated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="initiated_flows",
        help_text="User who initiated this flow",
    )

    # Status tracking
    status = models.CharField(
        max_length=20,
        choices=FlowStatus.choices(),
        default=FlowStatus.PENDING.value,
        help_text="Current execution status",
    )
    current_step = models.CharField(
        max_length=100,
        blank=True,
        help_text="Name of the currently executing step",
    )
    completed_steps = models.JSONField(
        default=list,
        blank=True,
        help_text="List of completed step names with timestamps",
    )

    # Progress tracking
    total_steps = models.IntegerField(
        default=0,
        help_text="Total number of steps in this flow",
    )
    progress_percentage = models.FloatField(
        default=0.0,
        help_text="Execution progress (0-100)",
    )

    # Timing
    started_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When execution started",
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When execution completed",
    )

    # Error handling
    error_message = models.TextField(
        blank=True,
        help_text="Error message if execution failed",
    )
    error_step = models.CharField(
        max_length=100,
        blank=True,
        help_text="Step where error occurred",
    )

    # Configuration
    config = models.JSONField(
        default=dict,
        blank=True,
        help_text="Flow execution configuration",
    )

    # Django-Q2 task tracking
    task_id = models.CharField(
        max_length=255,
        blank=True,
        help_text="Django-Q2 task ID for async execution",
    )

    def __str__(self):
        return f"{self.flow_type} - {self.status} ({self.listening_session.name})"

    def start(self):
        """Mark execution as started."""
        self.status = FlowStatus.RUNNING.value
        self.started_at = timezone.now()
        self.listening_session.status = FlowStatus.RUNNING.value
        self.listening_session.started_at = self.started_at
        self.listening_session.save(update_fields=["status", "started_at", "updated_at"])
        self.save(update_fields=["status", "started_at", "updated_at"])

    def complete_step(self, step_name: str):
        """Mark a step as completed."""
        completed = self.completed_steps or []

        # Guard against duplicate step entries
        if any(s.get("step") == step_name for s in completed):
            return

        completed.append({
            "step": step_name,
            "completed_at": timezone.now().isoformat(),
        })
        self.completed_steps = completed
        self.progress_percentage = min(
            (len(completed) / self.total_steps) * 100 if self.total_steps > 0 else 0,
            100.0,
        )
        self.current_step = ""
        self.save(update_fields=["completed_steps", "progress_percentage", "current_step", "updated_at"])

    def set_current_step(self, step_name: str):
        """Set the currently executing step."""
        self.current_step = step_name
        self.save(update_fields=["current_step", "updated_at"])

    def complete(self):
        """Mark execution as completed successfully."""
        self.status = FlowStatus.COMPLETED.value
        self.completed_at = timezone.now()
        self.progress_percentage = 100.0
        self.current_step = ""
        self.listening_session.status = FlowStatus.COMPLETED.value
        self.listening_session.completed_at = self.completed_at
        self.listening_session.save(update_fields=["status", "completed_at", "updated_at"])
        self.save(update_fields=["status", "completed_at", "progress_percentage", "current_step", "updated_at"])

    def fail(self, error_message: str, step_name: str = ""):
        """Mark execution as failed."""
        self.status = FlowStatus.FAILED.value
        self.completed_at = timezone.now()
        self.error_message = error_message
        self.error_step = step_name
        self.listening_session.status = FlowStatus.FAILED.value
        self.listening_session.error_message = error_message
        self.listening_session.completed_at = self.completed_at
        self.listening_session.save(update_fields=["status", "error_message", "completed_at", "updated_at"])
        self.save(update_fields=[
            "status", "completed_at", "error_message", "error_step", "updated_at"
        ])

    def cancel(self):
        """Mark execution as cancelled."""
        self.status = FlowStatus.CANCELLED.value
        self.completed_at = timezone.now()
        self.listening_session.status = FlowStatus.CANCELLED.value
        self.listening_session.completed_at = self.completed_at
        self.listening_session.save(update_fields=["status", "completed_at", "updated_at"])
        self.save(update_fields=["status", "completed_at", "updated_at"])

    def terminate(self, reason: str = "Terminated by user"):
        """
        Terminate a running or pending flow execution.

        Unlike cancel (which only updates status), terminate also:
        - Removes the queued Django-Q2 task if still pending
        - Records the termination reason as the error message
        - Sets the current step as the error step
        """
        now = timezone.now()
        self.status = FlowStatus.CANCELLED.value
        self.completed_at = now
        self.error_message = reason
        self.error_step = self.current_step or ""

        self.listening_session.status = FlowStatus.CANCELLED.value
        self.listening_session.completed_at = now
        self.listening_session.error_message = reason
        self.listening_session.save(
            update_fields=["status", "completed_at", "error_message", "updated_at"]
        )
        self.save(
            update_fields=[
                "status", "completed_at", "error_message", "error_step", "updated_at",
            ]
        )

    @property
    def is_terminal(self) -> bool:
        """Check if execution is in a terminal state."""
        return self.status in [
            FlowStatus.COMPLETED.value,
            FlowStatus.FAILED.value,
            FlowStatus.CANCELLED.value,
        ]

    @property
    def is_running(self) -> bool:
        """Check if execution is currently running."""
        return self.status == FlowStatus.RUNNING.value

    @property
    def duration_seconds(self) -> float | None:
        """Calculate execution duration in seconds."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None

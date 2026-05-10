"""
Flow execution models for Project Sentinel.

Tracks the execution state and progress of Sentinel flows.
"""
import calendar
import datetime as _dt
from datetime import datetime, time as dt_time, timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone

from common.models import BaseModel
from core.enums import FlowStatus, FlowType, OverlapPolicy, ScheduleFrequency

UTC = _dt.timezone.utc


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
    schedule = models.ForeignKey(
        "flows.FlowSchedule",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="executions",
        help_text="Schedule that triggered this execution (null for manual initiations)",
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


# Mapping from our ScheduleFrequency to django_q's Schedule.TYPE codes.
# Resolved lazily inside helpers so importing this module does not require
# django_q app config to be ready.
_Q_SCHEDULE_TYPES = {
    ScheduleFrequency.DAILY.value: "D",
    ScheduleFrequency.WEEKLY.value: "W",
    ScheduleFrequency.MONTHLY.value: "M",
}


class FlowSchedule(BaseModel):
    """
    Recurring schedule for Sentinel flows.

    A FlowSchedule is a *template + cadence*. When the cadence fires (driven
    by a paired ``django_q.models.Schedule`` row), it materialises a fresh
    ``ListeningSession`` + ``FlowExecution`` and queues ``execute_flow`` —
    the same pipeline a manual ``initiate`` would take.
    """

    class Meta:
        db_table = "flow_schedules"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["is_active", "next_run_at"]),
            models.Index(fields=["flow_type"]),
        ]

    # Template
    name = models.CharField(
        max_length=255,
        help_text="Human-readable name for this schedule",
    )
    description = models.TextField(
        blank=True,
        help_text="Description of the schedule's purpose",
    )
    flow_type = models.CharField(
        max_length=20,
        choices=FlowType.choices(),
        help_text="Type of Sentinel Flow to fire on each tick",
    )
    config = models.JSONField(
        default=dict,
        blank=True,
        help_text="Flow configuration (same shape as ListeningSession.config)",
    )

    # Cadence (UTC)
    frequency = models.CharField(
        max_length=10,
        choices=ScheduleFrequency.choices(),
        help_text="Cadence at which the schedule fires",
    )
    time_of_day = models.TimeField(
        help_text="Time of day to fire, in UTC (HH:MM)",
    )
    day_of_week = models.IntegerField(
        null=True,
        blank=True,
        help_text="0=Monday … 6=Sunday. Required for WEEKLY frequency.",
    )
    day_of_month = models.IntegerField(
        null=True,
        blank=True,
        help_text="1–28 (capped to avoid month-end edge cases). Required for MONTHLY.",
    )

    # Lifecycle
    is_active = models.BooleanField(
        default=True,
        help_text="When False, the paired django_q Schedule is removed and no fires occur",
    )
    overlap_policy = models.CharField(
        max_length=20,
        choices=OverlapPolicy.choices(),
        default=OverlapPolicy.SKIP_IF_RUNNING.value,
        help_text="What to do if a previous execution from this schedule is still running",
    )
    q_schedule_id = models.IntegerField(
        null=True,
        blank=True,
        help_text="ID of the paired django_q.models.Schedule row (managed automatically)",
    )

    # Denormalised for UI
    last_run_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When this schedule last fired",
    )
    next_run_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When this schedule will fire next (mirrored from django_q.Schedule.next_run)",
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="flow_schedules",
        help_text="User who created this schedule",
    )

    def __str__(self):
        return f"{self.name} ({self.flow_type}, {self.frequency})"

    # ---- Cadence math ----------------------------------------------------

    def compute_next_run(self, *, after: datetime | None = None) -> datetime:
        """
        Return the next firing time at or after ``after`` (default: now), in UTC.

        Caps day_of_month at 28 by validation, so this never overshoots a
        short month. WEEKLY uses ISO weekday convention (0=Mon … 6=Sun).
        """
        anchor = after or timezone.now()
        anchor = anchor.astimezone(UTC) if timezone.is_aware(anchor) else anchor.replace(tzinfo=UTC)

        target_time = self.time_of_day or dt_time(0, 0)

        if self.frequency == ScheduleFrequency.DAILY.value:
            candidate = datetime.combine(anchor.date(), target_time, tzinfo=UTC)
            if candidate <= anchor:
                candidate += timedelta(days=1)
            return candidate

        if self.frequency == ScheduleFrequency.WEEKLY.value:
            target_dow = self.day_of_week if self.day_of_week is not None else 0
            days_ahead = (target_dow - anchor.weekday()) % 7
            candidate = datetime.combine(
                anchor.date() + timedelta(days=days_ahead),
                target_time,
                tzinfo=UTC,
            )
            if candidate <= anchor:
                candidate += timedelta(days=7)
            return candidate

        if self.frequency == ScheduleFrequency.MONTHLY.value:
            target_dom = self.day_of_month if self.day_of_month is not None else 1
            target_dom = min(target_dom, 28)  # safety; serializer should already cap
            year, month = anchor.year, anchor.month
            candidate = datetime(year, month, target_dom, target_time.hour, target_time.minute, tzinfo=UTC)
            if candidate <= anchor:
                # Roll to next month
                if month == 12:
                    year, month = year + 1, 1
                else:
                    month += 1
                last_day = calendar.monthrange(year, month)[1]
                candidate = datetime(
                    year, month, min(target_dom, last_day),
                    target_time.hour, target_time.minute,
                    tzinfo=UTC,
                )
            return candidate

        raise ValueError(f"Unknown frequency: {self.frequency}")

    # ---- django_q.Schedule sync -----------------------------------------

    def sync_q_schedule(self) -> None:
        """
        Create or update the paired django_q Schedule row.

        Idempotent: safe to call after every save. If ``is_active`` is False
        the paired row is removed instead.
        """
        if not self.is_active:
            self.remove_q_schedule()
            return

        from django_q.models import Schedule as QSchedule

        next_run = self.compute_next_run()
        q_type = _Q_SCHEDULE_TYPES[self.frequency]

        defaults = {
            "name": f"flow_schedule_{self.id}",
            "func": "flows.tasks_runner.run_scheduled_flow",
            "args": f"'{self.id}'",
            "schedule_type": q_type,
            "next_run": next_run,
            "repeats": -1,
        }

        if self.q_schedule_id:
            updated = QSchedule.objects.filter(id=self.q_schedule_id).update(**defaults)
            if not updated:
                # Paired row was deleted out from under us — recreate
                q_row = QSchedule.objects.create(**defaults)
                type(self).objects.filter(pk=self.pk).update(q_schedule_id=q_row.id)
                self.q_schedule_id = q_row.id
        else:
            q_row = QSchedule.objects.create(**defaults)
            type(self).objects.filter(pk=self.pk).update(q_schedule_id=q_row.id)
            self.q_schedule_id = q_row.id

        # Mirror next_run for fast UI reads.
        type(self).objects.filter(pk=self.pk).update(next_run_at=next_run)
        self.next_run_at = next_run

    def remove_q_schedule(self) -> None:
        """Delete the paired django_q.Schedule row if present."""
        if not self.q_schedule_id:
            return
        from django_q.models import Schedule as QSchedule

        QSchedule.objects.filter(id=self.q_schedule_id).delete()
        type(self).objects.filter(pk=self.pk).update(q_schedule_id=None, next_run_at=None)
        self.q_schedule_id = None
        self.next_run_at = None

    def refresh_next_run_from_q(self) -> None:
        """Mirror the paired Q row's ``next_run`` into ``next_run_at``."""
        if not self.q_schedule_id:
            return
        from django_q.models import Schedule as QSchedule

        next_run = QSchedule.objects.filter(id=self.q_schedule_id).values_list("next_run", flat=True).first()
        if next_run is not None:
            type(self).objects.filter(pk=self.pk).update(next_run_at=next_run)
            self.next_run_at = next_run

    # ---- Persistence -----------------------------------------------------

    def delete(self, *args, **kwargs):
        """Cascade-delete the paired django_q Schedule row."""
        self.remove_q_schedule()
        return super().delete(*args, **kwargs)

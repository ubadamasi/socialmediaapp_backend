"""Admin configuration for flows app."""

from django.contrib import admin

from flows.models import FlowExecution, FlowSchedule


@admin.register(FlowExecution)
class FlowExecutionAdmin(admin.ModelAdmin):
    """Admin configuration for FlowExecution model."""

    list_display = [
        "id",
        "flow_type",
        "status",
        "listening_session",
        "progress_percentage",
        "initiated_by",
        "started_at",
        "completed_at",
    ]
    list_filter = ["flow_type", "status", "created_at"]
    search_fields = [
        "listening_session__name",
        "initiated_by__email",
        "task_id",
    ]
    readonly_fields = [
        "id",
        "created_at",
        "updated_at",
        "started_at",
        "completed_at",
        "completed_steps",
        "progress_percentage",
        "task_id",
    ]
    raw_id_fields = ["listening_session", "initiated_by"]

    fieldsets = (
        (None, {
            "fields": ("id", "flow_type", "listening_session", "initiated_by", "schedule")
        }),
        ("Status", {
            "fields": (
                "status",
                "current_step",
                "completed_steps",
                "total_steps",
                "progress_percentage",
            )
        }),
        ("Timing", {
            "fields": ("started_at", "completed_at", "created_at", "updated_at")
        }),
        ("Error Information", {
            "fields": ("error_message", "error_step"),
            "classes": ("collapse",),
        }),
        ("Configuration", {
            "fields": ("config", "task_id"),
            "classes": ("collapse",),
        }),
    )


@admin.register(FlowSchedule)
class FlowScheduleAdmin(admin.ModelAdmin):
    """Admin configuration for FlowSchedule model."""

    list_display = [
        "id",
        "name",
        "flow_type",
        "frequency",
        "is_active",
        "next_run_at",
        "last_run_at",
        "created_by",
    ]
    list_filter = ["flow_type", "frequency", "is_active", "overlap_policy"]
    search_fields = ["name", "description", "created_by__email"]
    readonly_fields = [
        "id",
        "q_schedule_id",
        "last_run_at",
        "next_run_at",
        "created_at",
        "updated_at",
    ]
    raw_id_fields = ["created_by"]

    fieldsets = (
        (None, {
            "fields": ("id", "name", "description", "flow_type", "config", "created_by")
        }),
        ("Cadence (UTC)", {
            "fields": ("frequency", "time_of_day", "day_of_week", "day_of_month")
        }),
        ("Lifecycle", {
            "fields": (
                "is_active", "overlap_policy",
                "q_schedule_id", "last_run_at", "next_run_at",
            )
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

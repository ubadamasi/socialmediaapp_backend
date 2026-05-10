"""Admin configuration for the alerts app."""

from django.contrib import admin

from alerts.models import Alert, ContentFlag, KeywordWatchlist


@admin.register(KeywordWatchlist)
class KeywordWatchlistAdmin(admin.ModelAdmin):
    """Admin configuration for KeywordWatchlist."""

    list_display = [
        "id", "name", "flag_type", "base_severity",
        "is_active", "created_by", "created_at",
    ]
    list_filter = ["flag_type", "is_active"]
    search_fields = ["name", "description", "created_by__email"]
    readonly_fields = ["id", "created_at", "updated_at"]
    raw_id_fields = ["created_by"]

    fieldsets = (
        (None, {
            "fields": ("id", "name", "description", "is_active", "created_by"),
        }),
        ("Matching rules", {
            "fields": ("keywords", "regex_patterns", "flag_type", "base_severity"),
        }),
        ("Notifications", {
            "fields": ("notification_emails",),
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )


@admin.register(ContentFlag)
class ContentFlagAdmin(admin.ModelAdmin):
    """Admin configuration for ContentFlag."""

    list_display = [
        "id", "flag_type", "source", "severity",
        "confidence", "post", "watchlist", "created_at",
    ]
    list_filter = ["flag_type", "source"]
    search_fields = ["post__post_id", "post__author_username", "matched_terms"]
    readonly_fields = ["id", "created_at", "updated_at"]
    raw_id_fields = ["post", "watchlist"]


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    """Admin configuration for Alert."""

    list_display = [
        "id", "flag_type", "severity", "status",
        "flag_count", "bucket_date", "signal", "created_at",
    ]
    list_filter = ["flag_type", "status", "bucket_date"]
    search_fields = [
        "signal__keyword", "listening_session__name",
        "acknowledged_by__email", "resolved_by__email",
    ]
    readonly_fields = [
        "id",
        "flag_count",
        "last_emailed_severity_band",
        "acknowledged_at",
        "resolved_at",
        "created_at",
        "updated_at",
    ]
    raw_id_fields = [
        "signal", "listening_session", "acknowledged_by", "resolved_by",
    ]
    filter_horizontal = ["flags"]

    fieldsets = (
        (None, {
            "fields": (
                "id", "signal", "listening_session", "flag_type",
                "severity", "bucket_date", "flag_count", "flags",
            ),
        }),
        ("Lifecycle", {
            "fields": (
                "status",
                "acknowledged_by", "acknowledged_at",
                "resolved_by", "resolved_at", "resolution_note",
            ),
        }),
        ("Notifications", {
            "fields": ("last_emailed_severity_band",),
            "classes": ("collapse",),
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

from django.contrib import admin

from .models import RecoveryCode, TOTPDevice


@admin.register(TOTPDevice)
class TOTPDeviceAdmin(admin.ModelAdmin):
    """Status only: the secret is never shown. Delete a device to reset a user's two-step sign-in."""

    list_display = ("user", "confirmed_at", "failed_attempts", "locked_until", "created_at")
    search_fields = ("user__email",)
    fields = ("user", "confirmed_at", "failed_attempts", "locked_until", "created_at")
    readonly_fields = fields

    def has_add_permission(self, request):
        return False


@admin.register(RecoveryCode)
class RecoveryCodeAdmin(admin.ModelAdmin):
    list_display = ("user", "used_at", "created_at")
    search_fields = ("user__email",)
    fields = ("user", "used_at", "created_at")
    readonly_fields = fields

    def has_add_permission(self, request):
        return False

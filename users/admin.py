"""
Django admin configuration for users app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import AdminUser, Role, ModulePermission, UserRole


class UserRoleInline(admin.TabularInline):
    """Inline admin for user roles."""

    model = UserRole
    fk_name = "user"  # Specify which FK to use (not assigned_by)
    extra = 1
    autocomplete_fields = ["role"]
    readonly_fields = ["assigned_by", "created_at"]

    def get_queryset(self, request):
        """Only show active roles by default."""
        return super().get_queryset(request).filter(is_active=True)


class ModulePermissionInline(admin.TabularInline):
    """Inline admin for module permissions."""

    model = ModulePermission
    extra = 1


@admin.register(AdminUser)
class AdminUserAdmin(UserAdmin):
    """Admin configuration for AdminUser model."""

    list_display = [
        "email",
        "first_name",
        "last_name",
        "get_primary_role_display",
        "is_staff",
        "is_active",
        "date_joined",
    ]
    list_filter = ["is_staff", "is_active", "date_joined", "user_roles__role"]
    search_fields = ["email", "first_name", "last_name"]
    ordering = ["-date_joined"]
    inlines = [UserRoleInline]

    # Override fieldsets to remove username field
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
        ("Additional Info", {"fields": ("last_login_ip", "created_by")}),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "password1", "password2"),
            },
        ),
    )

    readonly_fields = ["date_joined", "last_login", "created_at", "updated_at"]

    def get_primary_role_display(self, obj):
        """Get display name for the user's primary role."""
        role = obj.get_primary_role()
        return role.name if role else "-"

    get_primary_role_display.short_description = "Primary Role"


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Admin configuration for Role model."""

    list_display = ["name", "code", "level", "is_active", "created_at"]
    list_filter = ["is_active", "level"]
    search_fields = ["name", "code", "description"]
    ordering = ["level"]
    inlines = [ModulePermissionInline]

    fieldsets = (
        (None, {"fields": ("name", "code", "level")}),
        ("Details", {"fields": ("description", "is_active")}),
        ("Metadata", {"fields": ("created_at", "updated_at")}),
    )

    readonly_fields = ["created_at", "updated_at"]


@admin.register(ModulePermission)
class ModulePermissionAdmin(admin.ModelAdmin):
    """Admin configuration for ModulePermission model."""

    list_display = ["role", "module", "get_actions_display", "created_at"]
    list_filter = ["role", "module"]
    search_fields = ["role__name", "module"]
    ordering = ["role", "module"]
    autocomplete_fields = ["role"]

    def get_actions_display(self, obj):
        """Get formatted actions list."""
        if obj.actions:
            return ", ".join(obj.actions[:3]) + ("..." if len(obj.actions) > 3 else "")
        return "-"

    get_actions_display.short_description = "Actions"


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    """Admin configuration for UserRole model."""

    list_display = [
        "user",
        "role",
        "is_primary",
        "is_active",
        "assigned_by",
        "created_at",
    ]
    list_filter = ["role", "is_primary", "is_active"]
    search_fields = ["user__email", "role__name"]
    ordering = ["-created_at"]
    autocomplete_fields = ["user", "role", "assigned_by"]

    fieldsets = (
        (None, {"fields": ("user", "role")}),
        ("Status", {"fields": ("is_primary", "is_active")}),
        ("Audit", {"fields": ("assigned_by", "created_at", "updated_at")}),
    )

    readonly_fields = ["created_at", "updated_at"]

"""
User models for Project Sentinel.

Defines the AdminUser model for authentication and access control,
along with Role and Permission models.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models

from common.models import BaseModel, TimeStampedModel
from core.enums import Action, Module, RoleLevel
from users.managers import AdminUserManager


class AdminUser(AbstractUser, TimeStampedModel):
    """
    Extended user model for admin users.

    Uses email as the unique identifier for authentication
    instead of username.
    """

    class Meta:
        db_table = "admin_users"
        verbose_name = "Admin User"
        verbose_name_plural = "Admin Users"
        ordering = ["-date_joined"]

    # Remove username field - use email instead
    username = None

    # Email is the primary identifier
    email = models.EmailField(unique=True)

    # Tracking fields
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    # Audit fields
    created_by = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_users",
        help_text="User who created this account",
    )

    # Use email as the username field
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = AdminUserManager()

    def __str__(self):
        return self.email

    def get_full_name(self) -> str:
        """Return the full name of the user."""
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name or self.email

    @property
    def is_admin(self) -> bool:
        """Check if user has admin privileges."""
        return self.is_staff or self.is_superuser

    def get_roles(self):
        """Get all roles assigned to this user."""
        return Role.objects.filter(user_roles__user=self, user_roles__is_active=True)

    def get_primary_role(self):
        """Get the primary role for this user."""
        user_role = self.user_roles.filter(is_primary=True, is_active=True).first()
        if user_role:
            return user_role.role
        # Fall back to highest level role
        user_role = self.user_roles.filter(is_active=True).order_by("-role__level").first()
        return user_role.role if user_role else None

    def get_role_level(self) -> int:
        """Get the highest role level for this user."""
        role = self.get_primary_role()
        if role:
            return role.level
        # Default to viewer level if no role assigned
        return RoleLevel.VIEWER

    def has_module_permission(self, module: str, action: str) -> bool:
        """Check if user has permission for a specific module action."""
        # Superusers have all permissions
        if self.is_superuser:
            return True

        # Get user's roles
        roles = self.get_roles()
        if not roles.exists():
            return False

        # Check if any role has the required permission
        for role in roles:
            if role.has_permission(module, action):
                return True

        return False

    def has_role(self, role_code: str) -> bool:
        """Check if user has a specific role."""
        return self.user_roles.filter(
            role__code=role_code,
            is_active=True
        ).exists()

    def has_minimum_role_level(self, level: int) -> bool:
        """Check if user has at least the specified role level."""
        return self.get_role_level() >= level


class Role(BaseModel):
    """
    Role model for defining permission sets.

    Roles have hierarchical levels for simplified permission checking.
    """

    class Meta:
        db_table = "roles"
        verbose_name = "Role"
        verbose_name_plural = "Roles"
        ordering = ["level"]

    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    level = models.IntegerField(choices=RoleLevel.CHOICES)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    def has_permission(self, module: str, action: str) -> bool:
        """Check if this role has permission for a specific module action."""
        try:
            permission = self.module_permissions.get(module=module)
            return action in permission.actions
        except ModulePermission.DoesNotExist:
            return False

    def get_all_permissions(self) -> dict:
        """Get all permissions for this role as a dictionary."""
        permissions = {}
        for perm in self.module_permissions.all():
            permissions[perm.module] = perm.actions
        return permissions


class ModulePermission(BaseModel):
    """
    Module permission model defining allowed actions per module per role.
    """

    class Meta:
        db_table = "module_permissions"
        verbose_name = "Module Permission"
        verbose_name_plural = "Module Permissions"
        unique_together = ["role", "module"]
        ordering = ["role", "module"]

    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="module_permissions",
    )
    module = models.CharField(max_length=50, choices=Module.choices())
    actions = models.JSONField(
        default=list,
        help_text="List of allowed actions for this module",
    )

    def __str__(self):
        return f"{self.role.name} - {self.module}"


class UserRole(BaseModel):
    """
    User-Role assignment model.

    Links users to roles with assignment metadata.
    """

    class Meta:
        db_table = "user_roles"
        verbose_name = "User Role"
        verbose_name_plural = "User Roles"
        unique_together = ["user", "role"]
        ordering = ["-is_primary", "-role__level"]

    user = models.ForeignKey(
        AdminUser,
        on_delete=models.CASCADE,
        related_name="user_roles",
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="user_roles",
    )
    assigned_by = models.ForeignKey(
        AdminUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_roles",
        help_text="User who assigned this role",
    )
    is_primary = models.BooleanField(
        default=False,
        help_text="Primary role used for display and default permissions",
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.email} - {self.role.name}"

    def save(self, *args, **kwargs):
        """Ensure only one primary role per user."""
        if self.is_primary:
            # Unset other primary roles for this user
            UserRole.objects.filter(
                user=self.user,
                is_primary=True
            ).exclude(pk=self.pk).update(is_primary=False)
        super().save(*args, **kwargs)

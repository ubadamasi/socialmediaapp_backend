"""
Custom permissions for Project Sentinel.

Defines permission classes for role-based access control.
"""
from rest_framework.permissions import BasePermission

from core.enums import RoleLevel


class IsAdminUser(BasePermission):
    """
    Permission that only allows admin users.

    In MVP, all authenticated users are admin users.
    """

    def has_permission(self, request, view):
        """Check if user is authenticated and is staff."""
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
        )


class IsSuperUser(BasePermission):
    """
    Permission that only allows superusers.

    Used for sensitive operations like user management.
    """

    def has_permission(self, request, view):
        """Check if user is a superuser."""
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_superuser
        )


class IsOwnerOrAdmin(BasePermission):
    """
    Permission that allows owners or admin users.

    Uses role-based level checking for admin access.
    """

    # Minimum role level to be considered admin
    admin_level = RoleLevel.ADMINISTRATOR

    def has_object_permission(self, request, view, obj):
        """Check if user owns the object or has admin role."""
        if not request.user or not request.user.is_authenticated:
            return False

        # Users with admin role level can access anything
        if request.user.has_minimum_role_level(self.admin_level):
            return True

        # Superusers can access anything (fallback)
        if request.user.is_superuser:
            return True

        # Check if object has user/owner field
        if hasattr(obj, "user"):
            return obj.user == request.user
        if hasattr(obj, "owner"):
            return obj.owner == request.user
        if hasattr(obj, "created_by"):
            return obj.created_by == request.user

        return False


class HasModulePermission(BasePermission):
    """
    Permission class that checks module-level permissions.

    Usage in views:
        permission_classes = [IsAuthenticated, HasModulePermission]

        # Set module and action on the view
        module = 'signals'
        action_map = {
            'list': 'view',
            'retrieve': 'view',
            'create': 'create',
            'update': 'edit',
            'destroy': 'delete',
        }
    """

    def has_permission(self, request, view):
        """Check if user has permission for the module action."""
        if not request.user or not request.user.is_authenticated:
            return False

        # Get module from view
        module = getattr(view, 'permission_module', None)
        if not module:
            # No module restriction - allow authenticated users
            return True

        # Map view action to permission action
        action_map = getattr(view, 'permission_action_map', {})
        view_action = getattr(view, 'action', None)

        # Default action mapping
        default_action_map = {
            'list': 'view',
            'retrieve': 'view',
            'create': 'create',
            'update': 'edit',
            'partial_update': 'edit',
            'destroy': 'delete',
        }

        # Get the permission action
        action = action_map.get(view_action) or default_action_map.get(view_action)

        if not action:
            # Custom action - check if view has permission_action attribute
            action = getattr(view, 'permission_action', 'view')

        return request.user.has_module_permission(module, action)


class HasRoleLevel(BasePermission):
    """
    Permission class that checks minimum role level.

    Usage in views:
        permission_classes = [IsAuthenticated, HasRoleLevel]
        required_role_level = RoleLevel.OPERATOR
    """

    def has_permission(self, request, view):
        """Check if user has the required role level."""
        if not request.user or not request.user.is_authenticated:
            return False

        required_level = getattr(view, 'required_role_level', RoleLevel.VIEWER)
        return request.user.has_minimum_role_level(required_level)


class HasRole(BasePermission):
    """
    Permission class that checks for a specific role.

    Usage in views:
        permission_classes = [IsAuthenticated, HasRole]
        required_role = 'administrator'
    """

    def has_permission(self, request, view):
        """Check if user has the required role."""
        if not request.user or not request.user.is_authenticated:
            return False

        required_role = getattr(view, 'required_role', None)
        if not required_role:
            return True

        return request.user.has_role(required_role)


# Convenience permission classes for specific role levels

class IsViewer(BasePermission):
    """Permission that requires at least Viewer role level."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.has_minimum_role_level(RoleLevel.VIEWER)


class IsAnalyst(BasePermission):
    """Permission that requires at least Analyst role level."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.has_minimum_role_level(RoleLevel.ANALYST)


class IsOperator(BasePermission):
    """Permission that requires at least Operator role level."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.has_minimum_role_level(RoleLevel.OPERATOR)


class IsAdministrator(BasePermission):
    """Permission that requires Administrator role level."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.has_minimum_role_level(RoleLevel.ADMINISTRATOR)

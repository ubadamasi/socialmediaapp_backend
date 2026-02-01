"""
Permission mixins for Project Sentinel views.

Provides reusable mixins for module-level and ownership-based permissions.
"""
from rest_framework.permissions import IsAuthenticated

from core.enums import RoleLevel
from .permissions import HasModulePermission


class ModulePermissionMixin:
    """
    Mixin that integrates module/action permissions into views.

    Usage:
        class SignalViewSet(ModulePermissionMixin, viewsets.ModelViewSet):
            permission_module = 'signals'
            permission_action_map = {
                'list': 'view',
                'retrieve': 'view',
                'create': 'create',
                'enrich': 'enrich',
                'archive': 'archive',
            }
    """

    permission_module = None
    permission_action_map = {}
    permission_classes = [IsAuthenticated, HasModulePermission]

    def get_permission_action(self):
        """Get the permission action for the current view action."""
        action = getattr(self, 'action', None)

        # Check custom action map first
        if action in self.permission_action_map:
            return self.permission_action_map[action]

        # Default mappings
        default_map = {
            'list': 'view',
            'retrieve': 'view',
            'create': 'create',
            'update': 'edit',
            'partial_update': 'edit',
            'destroy': 'delete',
        }

        return default_map.get(action, 'view')


class OwnerFilterMixin:
    """
    Mixin that filters querysets by ownership for non-admin users.

    Users below a certain role level will only see their own resources.

    Usage:
        class FlowExecutionViewSet(OwnerFilterMixin, viewsets.ModelViewSet):
            owner_field = 'initiated_by'  # Field that links to user
            owner_filter_level = RoleLevel.ADMINISTRATOR  # Level at which filtering is bypassed

    The owner_field can be:
        - A simple field name: 'created_by'
        - A related field path: 'listening_session__created_by'
    """

    owner_field = 'created_by'
    owner_filter_level = RoleLevel.ADMINISTRATOR

    def get_queryset(self):
        """Filter queryset based on user role level."""
        queryset = super().get_queryset()

        user = self.request.user
        if not user or not user.is_authenticated:
            return queryset.none()

        # Check if user has sufficient role level to see all records
        if user.has_minimum_role_level(self.owner_filter_level):
            return queryset

        # Also allow superusers to see all
        if user.is_superuser:
            return queryset

        # Filter to only user's own records
        filter_kwargs = {self.owner_field: user}
        return queryset.filter(**filter_kwargs)


class RoleLevelMixin:
    """
    Mixin that restricts view access based on role level.

    Usage:
        class SystemMetricsView(RoleLevelMixin, APIView):
            required_role_level = RoleLevel.ADMINISTRATOR
    """

    required_role_level = RoleLevel.VIEWER

    def check_permissions(self, request):
        """Check role level before standard permission checks."""
        super().check_permissions(request)

        if request.user and request.user.is_authenticated:
            if not request.user.has_minimum_role_level(self.required_role_level):
                from rest_framework.exceptions import PermissionDenied
                level_name = RoleLevel.get_level_name(self.required_role_level)
                raise PermissionDenied(
                    f"This action requires {level_name} role or higher."
                )


class ModuleActionMixin:
    """
    Mixin for custom actions that need specific permission checks.

    Usage in a viewset action:
        @action(detail=True, methods=['post'])
        def enrich(self, request, pk=None):
            self.check_action_permission('enrich')
            # ... action logic
    """

    def check_action_permission(self, action_name: str):
        """Check if user has permission for a specific action on the module."""
        module = getattr(self, 'permission_module', None)
        if not module:
            return

        if not self.request.user.has_module_permission(module, action_name):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied(
                f"You don't have permission to {action_name} in {module}."
            )

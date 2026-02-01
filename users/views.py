"""
Views for the users app.

Provides authentication, user management, and role management endpoints.
"""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .models import AdminUser, Role, UserRole
from .permissions import IsAdminUser, IsAdministrator, IsSuperUser
from .serializers import (
    AdminUserSerializer,
    AdminUserCreateSerializer,
    CustomTokenObtainPairSerializer,
    PasswordChangeSerializer,
    RoleSerializer,
    RoleListSerializer,
    UserRoleSerializer,
    UserRoleAssignSerializer,
)


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom JWT token view with extended response."""

    serializer_class = CustomTokenObtainPairSerializer


class AdminUserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for admin user management.

    Provides CRUD operations for admin users.
    """

    queryset = AdminUser.objects.all()
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == "create":
            return AdminUserCreateSerializer
        return AdminUserSerializer

    def get_permissions(self):
        """Return appropriate permissions based on action."""
        if self.action == "create":
            # Only superusers can create new users
            return [IsAuthenticated(), IsSuperUser()]
        if self.action in ["update", "partial_update", "destroy"]:
            # Only superusers can modify/delete users
            return [IsAuthenticated(), IsSuperUser()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        """Create a new user and return full user details."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Return full user details using AdminUserSerializer
        response_serializer = AdminUserSerializer(user)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"])
    def me(self, request):
        """Get current user's profile."""
        serializer = AdminUserSerializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=["patch"])
    def update_profile(self, request):
        """Update current user's profile."""
        serializer = AdminUserSerializer(
            request.user,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(detail=False, methods=["post"])
    def change_password(self, request):
        """Change current user's password."""
        serializer = PasswordChangeSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"message": "Password changed successfully."},
            status=status.HTTP_200_OK,
        )


class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing roles.

    Administrators can view all roles.
    """

    queryset = Role.objects.filter(is_active=True)
    permission_classes = [IsAuthenticated, IsAdministrator]

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == "list":
            return RoleListSerializer
        return RoleSerializer

    @action(detail=True, methods=["get"])
    def permissions(self, request, pk=None):
        """Get all permissions for a specific role."""
        role = self.get_object()
        permissions = role.get_all_permissions()
        return Response(permissions)


class UserRoleViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user role assignments.

    Administrators can assign and revoke roles.
    """

    queryset = UserRole.objects.select_related("user", "role", "assigned_by")
    serializer_class = UserRoleSerializer
    permission_classes = [IsAuthenticated, IsAdministrator]

    def get_queryset(self):
        """Optionally filter by user."""
        queryset = super().get_queryset()
        user_id = self.request.query_params.get("user_id")
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        return queryset

    @action(detail=False, methods=["post"])
    def assign_role(self, request):
        """
        Assign a role to a user.

        Creates a new UserRole or updates existing one.
        """
        serializer = UserRoleAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_id = serializer.validated_data["user_id"]
        role_code = serializer.validated_data["role_code"]
        is_primary = serializer.validated_data["is_primary"]

        user = AdminUser.objects.get(id=user_id)
        role = Role.objects.get(code=role_code)

        user_role, created = UserRole.objects.update_or_create(
            user=user,
            role=role,
            defaults={
                "is_primary": is_primary,
                "is_active": True,
                "assigned_by": request.user,
            }
        )

        return Response(
            UserRoleSerializer(user_role).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"])
    def revoke(self, request, pk=None):
        """Revoke (deactivate) a user role assignment."""
        user_role = self.get_object()
        user_role.is_active = False
        user_role.save()
        return Response(
            {"message": "Role revoked successfully."},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"])
    def set_primary(self, request, pk=None):
        """Set a user role as the primary role."""
        user_role = self.get_object()
        user_role.is_primary = True
        user_role.save()  # save() handles unsetting other primary roles
        return Response(
            UserRoleSerializer(user_role).data,
            status=status.HTTP_200_OK,
        )

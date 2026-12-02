"""
Views for the users app.

Provides authentication, user management, and role management endpoints.
"""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.settings import api_settings as jwt_settings
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.views import APIView

from audit.models import AuditEvent
from audit.services import record
from mfa import services as mfa

from .models import AdminUser, Role, UserRole
from .permissions import IsAdministrator
from .serializers import (
    AdminUserSerializer,
    AdminUserCreateSerializer,
    CustomTokenObtainPairSerializer,
    PasswordChangeSerializer,
    ProfileUpdateSerializer,
    RoleSerializer,
    RoleListSerializer,
    UserRoleSerializer,
    UserRoleAssignSerializer,
)


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Sign-in, POST {email, password}. The response is one of:
      - the JWT pair and user summary (no second step needed);
      - {"mfa_required": true, "mfa_token"}: send a code to /auth/mfa/verify/;
      - {"mfa_setup_required": true, "mfa_token"}: the role requires two-step sign-in; enrol via /auth/mfa/setup/.
    Every attempt is recorded in the audit trail; attempts are rate-limited per client (throttle scope "auth").
    """

    serializer_class = CustomTokenObtainPairSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        email = str(request.data.get("email", ""))[:254] if hasattr(request.data, "get") else ""
        try:
            serializer.is_valid(raise_exception=True)
        except (AuthenticationFailed, TokenError) as exc:
            record("auth.login", outcome=AuditEvent.Outcome.FAILURE, request=request, actor_email=email,
                   status_code=401, details={"reason": "invalid_credentials"})
            if isinstance(exc, TokenError):
                raise InvalidToken(exc.args[0])
            raise
        user = serializer.user
        if mfa.confirmed_device(user):
            record("auth.password", outcome=AuditEvent.Outcome.SUCCESS, request=request, actor=user,
                   details={"next": "mfa_verify"})
            return Response({"mfa_required": True, "mfa_token": mfa.issue_challenge(user, mfa.PURPOSE_VERIFY)})
        if mfa.required_for(user):
            record("auth.password", outcome=AuditEvent.Outcome.SUCCESS, request=request, actor=user,
                   details={"next": "mfa_setup"})
            return Response({"mfa_setup_required": True,
                             "mfa_token": mfa.issue_challenge(user, mfa.PURPOSE_SETUP)})
        record("auth.login", outcome=AuditEvent.Outcome.SUCCESS, request=request, actor=user,
               details={"stage": "complete"})
        return Response(mfa.issue_tokens(user))


class AdminUserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for admin user management.

    Provides CRUD operations for admin users.
    """

    queryset = AdminUser.objects.all()
    permission_classes = [IsAuthenticated, IsAdministrator]  # see get_permissions

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == "create":
            return AdminUserCreateSerializer
        return AdminUserSerializer

    def get_permissions(self):
        """
        Account management (list, view, create, edit, delete, reset two-step sign-in) is the Administrator role's,
        as in the RBAC matrix; every signed-in user manages only their own profile and password.
        """
        if self.action in ["me", "update_profile", "change_password"]:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdministrator()]

    def perform_update(self, serializer):
        """An administrator cannot deactivate their own account (it would lock them out)."""
        if serializer.instance == self.request.user and serializer.validated_data.get("is_active") is False:
            from rest_framework.exceptions import ValidationError

            raise ValidationError({"is_active": "You cannot deactivate your own account."})
        serializer.save()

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
        """Update the current user's name (nothing else: see ProfileUpdateSerializer)."""
        serializer = ProfileUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(AdminUserSerializer(request.user).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsAdministrator])
    def reset_mfa(self, request, pk=None):
        """Remove a user's authenticator and recovery codes (lost phone). Administrators only; audited."""
        user = self.get_object()
        mfa.reset(user)
        return Response(
            {"message": "Two-step sign-in reset. The user sets it up again at their next sign-in."},
            status=status.HTTP_200_OK,
        )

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

    Administrators can assign and revoke roles. Assignments are changed only through create, assign_role, revoke and
    set_primary: no PUT, PATCH or DELETE, which would bypass revoke's guard for the last active Administrator.
    """

    queryset = UserRole.objects.select_related("user", "role", "assigned_by")
    serializer_class = UserRoleSerializer
    permission_classes = [IsAuthenticated, IsAdministrator]
    http_method_names = ["get", "post", "head", "options"]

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
        if user_role.role.code == "administrator" and user_role.is_active:
            remaining = UserRole.objects.filter(
                role__code="administrator", is_active=True, user__is_active=True
            ).exclude(pk=user_role.pk)
            if not remaining.exists():
                return Response(
                    {"error": "This is the last active Administrator; assign the role to someone else first."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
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


class LogoutView(APIView):
    """
    Sign-out, POST {refresh}: the refresh token is blacklisted, so the session cannot be renewed; the short-lived access
    token lapses within the hour. Allowed without a valid access token (it may already have expired). Recorded in the
    audit trail (auth.logout).
    """

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        try:
            refresh = RefreshToken(str(request.data.get("refresh") or ""))
            user_id = refresh.get(jwt_settings.USER_ID_CLAIM)
            refresh.blacklist()
        except TokenError:
            record("auth.logout", outcome=AuditEvent.Outcome.FAILURE, request=request,
                   details={"reason": "invalid or expired refresh token"})
            return Response({"detail": "Invalid or expired token."}, status=status.HTTP_400_BAD_REQUEST)
        record("auth.logout", outcome=AuditEvent.Outcome.SUCCESS, request=request,
               actor=AdminUser.objects.filter(pk=user_id).first())
        return Response(status=status.HTTP_205_RESET_CONTENT)

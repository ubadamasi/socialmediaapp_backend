"""
Serializers for the users app.

Provides serialization for AdminUser, Roles, and JWT tokens.
"""
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenObtainSerializer

from .models import AdminUser, ModulePermission, Role, UserRole


class ModulePermissionSerializer(serializers.ModelSerializer):
    """Serializer for ModulePermission model."""

    class Meta:
        model = ModulePermission
        fields = ["id", "module", "actions"]
        read_only_fields = ["id"]


class RoleListSerializer(serializers.ModelSerializer):
    """Simplified serializer for role lists."""

    class Meta:
        model = Role
        fields = ["id", "name", "code", "level"]


class RoleSerializer(serializers.ModelSerializer):
    """Full serializer for Role model with permissions."""

    permissions = ModulePermissionSerializer(
        source="module_permissions",
        many=True,
        read_only=True,
    )

    class Meta:
        model = Role
        fields = [
            "id",
            "name",
            "code",
            "level",
            "description",
            "is_active",
            "permissions",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class UserRoleSerializer(serializers.ModelSerializer):
    """Serializer for UserRole model."""

    role = RoleListSerializer(read_only=True)
    role_id = serializers.UUIDField(write_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)
    assigned_by_email = serializers.CharField(
        source="assigned_by.email",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = UserRole
        fields = [
            "id",
            "user",
            "user_email",
            "role",
            "role_id",
            "assigned_by",
            "assigned_by_email",
            "is_primary",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "assigned_by",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        """Create user role with assigned_by from request."""
        role_id = validated_data.pop("role_id")
        role = Role.objects.get(id=role_id)
        validated_data["role"] = role

        request = self.context.get("request")
        if request and request.user.is_authenticated:
            validated_data["assigned_by"] = request.user

        return super().create(validated_data)


class UserRoleAssignSerializer(serializers.Serializer):
    """Serializer for assigning a role to a user."""

    user_id = serializers.IntegerField()
    role_code = serializers.CharField()
    is_primary = serializers.BooleanField(default=True)

    def validate_role_code(self, value):
        """Validate role exists."""
        if not Role.objects.filter(code=value, is_active=True).exists():
            raise serializers.ValidationError(f"Role '{value}' does not exist.")
        return value

    def validate_user_id(self, value):
        """Validate user exists."""
        if not AdminUser.objects.filter(id=value).exists():
            raise serializers.ValidationError(f"User with ID {value} does not exist.")
        return value


class AdminUserSerializer(serializers.ModelSerializer):
    """Serializer for AdminUser model."""

    full_name = serializers.CharField(source="get_full_name", read_only=True)
    primary_role = serializers.SerializerMethodField()
    role_level = serializers.SerializerMethodField()
    roles = serializers.SerializerMethodField()
    mfa_enabled = serializers.SerializerMethodField()

    class Meta:
        model = AdminUser
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "is_active",
            "is_staff",
            "primary_role",
            "role_level",
            "roles",
            "mfa_enabled",
            "date_joined",
            "last_login",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "date_joined",
            "last_login",
            "created_at",
            "updated_at",
        ]

    def get_primary_role(self, obj):
        """Get the user's primary role."""
        role = obj.get_primary_role()
        if role:
            return RoleListSerializer(role).data
        return None

    def get_role_level(self, obj):
        """Get the user's highest role level."""
        return obj.get_role_level()

    def get_roles(self, obj):
        """Get all roles assigned to the user."""
        roles = obj.get_roles()
        return RoleListSerializer(roles, many=True).data

    def get_mfa_enabled(self, obj):
        """Whether the user has a confirmed authenticator (two-step sign-in)."""
        from mfa.services import confirmed_device

        return confirmed_device(obj) is not None


class AdminUserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new admin users."""

    password = serializers.CharField(write_only=True)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = AdminUser
        fields = [
            "email",
            "password",
            "password_confirm",
            "first_name",
            "last_name",
        ]

    def validate(self, attrs):
        """Validate passwords match and meet the password policy (AUTH_PASSWORD_VALIDATORS)."""
        if attrs["password"] != attrs.pop("password_confirm"):
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match."}
            )
        candidate = AdminUser(
            email=attrs.get("email", ""),
            first_name=attrs.get("first_name", ""),
            last_name=attrs.get("last_name", ""),
        )
        try:
            validate_password(attrs["password"], candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)})
        return attrs

    def create(self, validated_data):
        """Create user with hashed password."""
        user = AdminUser.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            first_name=validated_data.get("first_name", ""),
            last_name=validated_data.get("last_name", ""),
            is_staff=True,  # All users are staff in MVP
        )

        # Set created_by if request has user
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            user.created_by = request.user
            user.save()

        return user


def token_user_payload(user):
    """The user summary returned with every JWT pair (sign-in, MFA verification)."""
    primary_role = user.get_primary_role()
    role_data = None
    if primary_role:
        role_data = {
            "code": primary_role.code,
            "name": primary_role.name,
            "level": primary_role.level,
        }
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.get_full_name(),
        "role": role_data,
        "role_level": user.get_role_level(),
    }


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Sign-in, first step: checks the email and password only. The view then issues the JWT pair or asks for the
    second step (mfa.services); get_token() builds the token with role claims either way.
    """

    @classmethod
    def get_token(cls, user):
        """Add custom claims including role information to the token."""
        from mfa.services import confirmed_device

        token = super().get_token(user)

        # Add custom claims
        token["email"] = user.email
        token["is_staff"] = user.is_staff
        token["mfa"] = confirmed_device(user) is not None

        # Add role claims
        primary_role = user.get_primary_role()
        if primary_role:
            token["role"] = primary_role.code
            token["role_level"] = primary_role.level
            token["permissions"] = primary_role.get_all_permissions()
        else:
            token["role"] = None
            token["role_level"] = 0
            token["permissions"] = {}

        return token

    def validate(self, attrs):
        """Check the credentials (sets self.user, or raises AuthenticationFailed). No token is minted here."""
        TokenObtainSerializer.validate(self, attrs)
        return {}


class PasswordChangeSerializer(serializers.Serializer):
    """Serializer for password change."""

    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)
    new_password_confirm = serializers.CharField(write_only=True)

    def validate_old_password(self, value):
        """Validate old password is correct."""
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate(self, attrs):
        """Validate new passwords match."""
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError(
                {"new_password_confirm": "New passwords do not match."}
            )
        try:
            validate_password(attrs["new_password"], self.context["request"].user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"new_password": list(exc.messages)})
        return attrs

    def save(self):
        """Update the password and end every other session: all the user's refresh tokens are blacklisted."""
        from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save()
        for token in OutstandingToken.objects.filter(user=user):
            BlacklistedToken.objects.get_or_create(token=token)
        return user


class ProfileUpdateSerializer(serializers.ModelSerializer):
    """What a user may change about themselves: their name. Email, status and roles are an administrator's."""

    class Meta:
        model = AdminUser
        fields = ["first_name", "last_name"]

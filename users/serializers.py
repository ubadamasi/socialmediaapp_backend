"""
Serializers for the users app.

Provides serialization for AdminUser, Roles, and JWT tokens.
"""
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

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


class AdminUserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new admin users."""

    password = serializers.CharField(write_only=True, min_length=8)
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
        """Validate passwords match."""
        if attrs["password"] != attrs.pop("password_confirm"):
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match."}
            )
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


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom JWT token serializer with role claims."""

    @classmethod
    def get_token(cls, user):
        """Add custom claims including role information to the token."""
        token = super().get_token(user)

        # Add custom claims
        token["email"] = user.email
        token["is_staff"] = user.is_staff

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
        """Add user data with role info to response."""
        data = super().validate(attrs)

        # Get role info
        primary_role = self.user.get_primary_role()
        role_data = None
        if primary_role:
            role_data = {
                "code": primary_role.code,
                "name": primary_role.name,
                "level": primary_role.level,
            }

        # Add user info to response
        data["user"] = {
            "id": self.user.id,
            "email": self.user.email,
            "full_name": self.user.get_full_name(),
            "role": role_data,
            "role_level": self.user.get_role_level(),
        }

        return data


class PasswordChangeSerializer(serializers.Serializer):
    """Serializer for password change."""

    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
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
        return attrs

    def save(self):
        """Update user password."""
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save()
        return user

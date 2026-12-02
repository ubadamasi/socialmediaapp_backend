"""
URL configuration for the users app.

Provides authentication, user management, and role management endpoints.
"""
from django.urls import path, include
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    CustomTokenObtainPairView,
    LogoutView,
    AdminUserViewSet,
    RoleViewSet,
    UserRoleViewSet,
)

# SimpleRouter, as in every other app: no browsable API root at /api/v1/ and no format-suffix routes.
router = SimpleRouter()
router.register(r"users", AdminUserViewSet, basename="user")
router.register(r"roles", RoleViewSet, basename="role")
router.register(r"user-roles", UserRoleViewSet, basename="user-role")

urlpatterns = [
    # Authentication endpoints
    path("auth/token/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("auth/mfa/", include("mfa.urls")),

    # User management, role, and user-role endpoints
    path("", include(router.urls)),
]

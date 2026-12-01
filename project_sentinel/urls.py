"""
URL configuration for project_sentinel project.

API endpoints are versioned under /api/v1/.
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    """Health check endpoint."""
    return Response({"status": "healthy", "version": "1.0.0"})


urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),

    # Health check
    path("health/", health_check, name="health_check"),

    # DRF browsable API login/logout
    path("api-auth/", include("rest_framework.urls", namespace="rest_framework")),

    # API v1
    path("api/v1/", include("users.urls")),
    path("api/v1/flows/", include("flows.urls")),
    path("api/v1/dashboard/", include("reporting.urls")),
    path("api/v1/", include("listening.urls")),
    path("api/v1/signals/", include("signals.urls")),
    path("api/v1/system/", include("system.urls")),
    path("api/v1/alerts/", include("alerts.urls")),
    path("api/v1/audit/", include("audit.urls")),
]

"""
Views for system monitoring.

Provides API endpoints for system metrics and service health checks.
"""
import logging

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from system.serializers import (
    SystemMetricsSerializer,
    AllServicesStatusSerializer,
    DetailedStatusSerializer,
)
from system.services import SystemMetricsService, ServiceHealthService
from users.permissions import IsAdministrator

logger = logging.getLogger(__name__)


class SystemMetricsView(APIView):
    """
    API endpoint for system metrics.

    Returns CPU, memory, storage, and database metrics.

    Permissions: Administrator only
    """

    permission_classes = [IsAuthenticated, IsAdministrator]

    def get(self, request):
        """Get current system metrics."""
        try:
            metrics = SystemMetricsService.get_all_metrics()
            serializer = SystemMetricsSerializer(data=metrics)

            if serializer.is_valid():
                return Response(serializer.data)
            return Response(metrics)  # Return raw data if serialization fails

        except Exception as e:
            logger.error(f"Failed to get system metrics: {e}")
            return Response(
                {"error": f"Failed to retrieve system metrics: {e}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class ServiceStatusView(APIView):
    """
    API endpoint for service health status.

    Returns health status of all dependent services.

    Permissions: Administrator only
    """

    permission_classes = [IsAuthenticated, IsAdministrator]

    def get(self, request):
        """Get service health status."""
        try:
            status_data = ServiceHealthService.get_all_service_status()
            serializer = AllServicesStatusSerializer(data=status_data)

            if serializer.is_valid():
                return Response(serializer.data)
            return Response(status_data)

        except Exception as e:
            logger.error(f"Failed to get service status: {e}")
            return Response(
                {"error": f"Failed to retrieve service status: {e}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class DetailedStatusView(APIView):
    """
    API endpoint for detailed system status.

    Returns comprehensive status including system info, Django info, and uptime.

    Permissions: Administrator only
    """

    permission_classes = [IsAuthenticated, IsAdministrator]

    def get(self, request):
        """Get detailed system status."""
        try:
            status_data = ServiceHealthService.get_detailed_status()
            serializer = DetailedStatusSerializer(data=status_data)

            if serializer.is_valid():
                return Response(serializer.data)
            return Response(status_data)

        except Exception as e:
            logger.error(f"Failed to get detailed status: {e}")
            return Response(
                {"error": f"Failed to retrieve detailed status: {e}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class QuickHealthView(APIView):
    """
    Quick health check endpoint.

    Returns minimal health status without authentication.
    Suitable for load balancer health checks.
    """

    permission_classes = []  # No authentication required

    def get(self, request):
        """Quick health check."""
        try:
            db_status = ServiceHealthService.check_database()
            is_healthy = db_status.get("status") == "healthy"

            return Response(
                {
                    "status": "healthy" if is_healthy else "unhealthy",
                    "database": db_status.get("status"),
                },
                status=status.HTTP_200_OK if is_healthy else status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except Exception as e:
            return Response(
                {"status": "unhealthy", "error": str(e)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

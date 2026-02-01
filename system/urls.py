"""URL configuration for system monitoring app."""

from django.urls import path

from system.views import (
    SystemMetricsView,
    ServiceStatusView,
    DetailedStatusView,
    QuickHealthView,
)

urlpatterns = [
    path("metrics/", SystemMetricsView.as_view(), name="system-metrics"),
    path("status/", ServiceStatusView.as_view(), name="service-status"),
    path("status/detailed/", DetailedStatusView.as_view(), name="detailed-status"),
    path("health/", QuickHealthView.as_view(), name="quick-health"),
]

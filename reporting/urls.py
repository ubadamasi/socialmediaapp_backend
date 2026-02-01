"""URL configuration for reporting app."""

from django.urls import path, include
from rest_framework.routers import SimpleRouter

from reporting.views import (
    DashboardOverviewView,
    SessionSummaryView,
    SessionExportView,
    TrendingSignalsView,
    SentimentTrendsView,
    ReportTemplatesView,
    ReportViewSet,
    KeywordFrequencyView,
    PlatformDistributionView,
    EngagementMetricsView,
    TopAuthorsView,
    ContentTimelineView,
)

router = SimpleRouter()
router.register("reports", ReportViewSet, basename="reports")

urlpatterns = [
    # Dashboard endpoints
    path("overview/", DashboardOverviewView.as_view(), name="dashboard-overview"),
    path("session/<uuid:session_id>/", SessionSummaryView.as_view(), name="session-summary"),
    path("session/<uuid:session_id>/export/", SessionExportView.as_view(), name="session-export"),
    path("trending/", TrendingSignalsView.as_view(), name="trending-signals"),
    path("sentiment-trends/", SentimentTrendsView.as_view(), name="sentiment-trends"),

    # Report endpoints
    path("reports/templates/", ReportTemplatesView.as_view(), name="report-templates"),
    path("", include(router.urls)),

    # Analytics endpoints
    path("analytics/keywords/", KeywordFrequencyView.as_view(), name="keyword-frequency"),
    path("analytics/platforms/", PlatformDistributionView.as_view(), name="platform-distribution"),
    path("analytics/engagement/", EngagementMetricsView.as_view(), name="engagement-metrics"),
    path("analytics/authors/", TopAuthorsView.as_view(), name="top-authors"),
    path("analytics/timeline/", ContentTimelineView.as_view(), name="content-timeline"),
]

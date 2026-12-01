"""
Views for reporting and dashboard API.
"""
import json
import logging

from django.http import HttpResponse
from rest_framework import views, viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from common.csvsafe import safe_csv_writer
from common.params import int_param, uuid_param
from core.enums import RoleLevel
from listening.models import ListeningSession
from reporting.aggregators import DashboardAggregator
from reporting.exporters import CSVExporter, JSONExporter
from reporting.models import Report
from reporting.report_generator import ReportGenerator
from reporting.serializers import (
    SystemOverviewSerializer,
    SessionSummarySerializer,
    TrendingSignalSerializer,
    SentimentTrendSerializer,
    ExportRequestSerializer,
    ReportTemplateSerializer,
    ReportGenerateRequestSerializer,
    ReportListSerializer,
    ReportDetailSerializer,
)
from users.mixins import ModulePermissionMixin, OwnerFilterMixin, RoleLevelMixin, ModuleActionMixin
from users.permissions import HasModulePermission, IsViewer, IsAnalyst

logger = logging.getLogger(__name__)


class DashboardOverviewView(views.APIView):
    """
    Dashboard overview endpoint.

    Returns system-wide metrics and statistics.

    Permissions: Viewer+
    """

    permission_classes = [IsAuthenticated, IsViewer]

    def get(self, request):
        """Get system overview metrics."""
        data = DashboardAggregator.get_system_overview()
        return Response(data)


class SessionSummaryView(views.APIView):
    """
    Session summary endpoint.

    Returns detailed metrics for a specific listening session.

    Permissions: Viewer+
    """

    permission_classes = [IsAuthenticated, IsViewer]

    def get(self, request, session_id):
        """Get session summary."""
        try:
            session = ListeningSession.objects.get(id=session_id)
        except ListeningSession.DoesNotExist:
            return Response(
                {"error": "Session not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check access (below Administrator level can only see their own sessions)
        if not request.user.has_minimum_role_level(RoleLevel.ADMINISTRATOR) and session.created_by != request.user:
            return Response(
                {"error": "Access denied"},
                status=status.HTTP_403_FORBIDDEN,
            )

        data = DashboardAggregator.get_session_summary(session)
        return Response(data)


class SessionExportView(views.APIView):
    """
    Session data export endpoint.

    Exports session data in various formats.

    Permissions: Analyst+ (requires export permission)
    """

    permission_classes = [IsAuthenticated, IsAnalyst]

    def get(self, request, session_id):
        """Export session data."""
        # Check export permission
        if not request.user.has_module_permission("reporting", "export"):
            return Response(
                {"error": "Export permission required"},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = ExportRequestSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        export_format = serializer.validated_data.get("export_format", "csv")
        data_type = serializer.validated_data.get("data_type", "posts")

        try:
            session = ListeningSession.objects.get(id=session_id)
        except ListeningSession.DoesNotExist:
            return Response(
                {"error": "Session not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check access (below Administrator level can only see their own sessions)
        if not request.user.has_minimum_role_level(RoleLevel.ADMINISTRATOR) and session.created_by != request.user:
            return Response(
                {"error": "Access denied"},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Generate filename
        filename = f"sentinel_{session.name}_{data_type}"

        if export_format == "csv":
            content_type = "text/csv"
            filename += ".csv"

            if data_type == "posts":
                content = CSVExporter.export_session_posts(session)
            elif data_type == "articles":
                content = CSVExporter.export_session_articles(session)
            elif data_type == "signals":
                content = CSVExporter.export_session_signals(session)
            else:
                return Response(
                    {"error": "CSV export not available for 'full' data type"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        else:  # json
            content_type = "application/json"
            filename += ".json"
            content = JSONExporter.export_session_full(session)

        response = HttpResponse(content, content_type=content_type)
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response


class TrendingSignalsView(views.APIView):
    """
    Trending signals endpoint.

    Returns currently trending signals across recent sessions.

    Permissions: Viewer+
    """

    permission_classes = [IsAuthenticated, IsViewer]

    def get(self, request):
        """Get trending signals."""
        days = int_param(request.query_params, "days", 7, 1, 90)
        limit = int_param(request.query_params, "limit", 10, 1, 50)

        data = DashboardAggregator.get_trending_signals(days=days, limit=limit)
        return Response(data)


class SentimentTrendsView(views.APIView):
    """
    Sentiment trends endpoint.

    Returns sentiment trends over time.

    Permissions: Viewer+
    """

    permission_classes = [IsAuthenticated, IsViewer]

    def get(self, request):
        """Get sentiment trends."""
        days = int_param(request.query_params, "days", 30, 1, 365)

        data = DashboardAggregator.get_sentiment_trends(days=days)
        return Response(data)


class ReportTemplatesView(views.APIView):
    """
    Report templates endpoint.

    Returns available report templates and their requirements.

    Permissions: Viewer+
    """

    permission_classes = [IsAuthenticated, IsViewer]

    def get(self, request):
        """Get available report templates."""
        templates = ReportGenerator.get_available_templates()
        serializer = ReportTemplateSerializer(templates, many=True)
        return Response(serializer.data)


class ReportViewSet(
    ModulePermissionMixin,
    OwnerFilterMixin,
    ModuleActionMixin,
    viewsets.ReadOnlyModelViewSet
):
    """
    ViewSet for generated reports.

    Provides list, retrieve, generate, and download capabilities.

    Permissions:
    - view: Viewer+
    - generate: Analyst+
    - download: Analyst+
    """

    queryset = Report.objects.select_related("created_by", "session").all()
    permission_classes = [IsAuthenticated, HasModulePermission]
    permission_module = "reporting"
    permission_action_map = {
        "list": "view",
        "retrieve": "view",
        "recent": "view",
        "generate": "generate_report",
        "download": "download",
    }
    owner_field = "created_by"
    owner_filter_level = RoleLevel.ADMINISTRATOR

    def get_serializer_class(self):
        if self.action == "list":
            return ReportListSerializer
        return ReportDetailSerializer

    def get_queryset(self):
        """Filter reports based on query parameters (owner filter handled by mixin)."""
        qs = super().get_queryset()

        # Filter by template
        template = self.request.query_params.get("template")
        if template:
            qs = qs.filter(template=template)

        # Filter by status
        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)

        # Filter by session
        session_id = uuid_param(self.request.query_params, "session_id")   # 400 when not a UUID (common.params)
        if session_id:
            qs = qs.filter(session_id=session_id)

        return qs

    @action(detail=False, methods=["post"])
    def generate(self, request):
        """
        Generate a new report.

        Request body should include template, format, and required parameters.
        Requires: Analyst role or higher.
        """
        self.check_action_permission("generate_report")
        serializer = ReportGenerateRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        template = data["template"]
        report_format = data.get("format", "json")

        # Build report name
        name = data.get("name") or f"{template.replace('_', ' ').title()} Report"

        # Build config from validated data
        config = {
            "include_posts": data.get("options", {}).get("include_posts", True),
            "include_charts": data.get("options", {}).get("include_charts", True),
        }

        # A report on a session follows the session-summary rule: below Administrator, own sessions only.
        if data.get("session_id") and not request.user.has_minimum_role_level(RoleLevel.ADMINISTRATOR):
            if not ListeningSession.objects.filter(id=data["session_id"], created_by=request.user).exists():
                return Response(
                    {"error": "Access denied"},
                    status=status.HTTP_403_FORBIDDEN,
                )

        # Add template-specific params
        if data.get("session_id"):
            config["session_id"] = str(data["session_id"])
        if data.get("signal_id"):
            config["signal_id"] = str(data["signal_id"])
        if data.get("days"):
            config["days"] = data["days"]

        # Create report record
        report = Report.objects.create(
            name=name,
            template=template,
            format=report_format,
            config=config,
            created_by=request.user,
            session_id=data.get("session_id"),
        )

        # Generate report synchronously for now
        # In production, this could be queued async
        try:
            ReportGenerator.generate_report(report)

            return Response({
                "message": "Report generated successfully",
                "report_id": str(report.id),
                "status": report.status,
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            logger.error(f"Failed to generate report: {e}")
            return Response({
                "message": "Report generation failed",
                "report_id": str(report.id),
                "error": str(e),
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        """
        Download report content as a file.
        Requires: Analyst role or higher.
        """
        self.check_action_permission("download")
        report = self.get_object()

        if not report.is_completed:
            return Response(
                {"error": "Report is not ready for download"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        safe_name = report.name.replace(" ", "_")

        # Serve from file if available (pre-generated CSV/PDF)
        if report.file_path:
            try:
                with open(report.file_path, "rb") as f:
                    content = f.read()

                if report.format == "csv":
                    content_type = "text/csv"
                    filename = f"{safe_name}.csv"
                else:
                    content_type = "application/pdf"
                    filename = f"{safe_name}.pdf"

            except FileNotFoundError:
                return Response(
                    {"error": "Report file not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )

        # Serve in-memory content
        elif report.content is not None:
            if report.format == "pdf":
                from reporting.pdf_generator import generate_pdf
                content = generate_pdf(report.content)
                content_type = "application/pdf"
                filename = f"{safe_name}.pdf"
            elif report.format == "csv":
                content = self._convert_report_to_csv(report.content)
                content_type = "text/csv"
                filename = f"{safe_name}.csv"
            else:
                content = json.dumps(report.content, indent=2)
                content_type = "application/json"
                filename = f"{safe_name}.json"

        else:
            return Response(
                {"error": "No content available for download"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        response = HttpResponse(content, content_type=content_type)
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

    @staticmethod
    def _convert_report_to_csv(content: dict) -> str:
        """Convert report JSON content to CSV format."""
        import io

        output = io.StringIO()
        writer = safe_csv_writer(output)

        # Write report title
        title = content.get("title", "Report")
        writer.writerow(["Report", title])
        writer.writerow([])

        # Write metadata if present
        metadata = content.get("_metadata", {})
        if metadata:
            writer.writerow(["Generated At", metadata.get("generated_at", "")])
            writer.writerow(["Template", metadata.get("template", "")])
            writer.writerow([])

        # Write summary/statistics section
        for section_key in ["summary", "statistics", "metrics"]:
            section = content.get(section_key)
            if isinstance(section, dict):
                writer.writerow([section_key.title()])
                for key, value in section.items():
                    if isinstance(value, dict):
                        writer.writerow([f"  {key}"])
                        for k, v in value.items():
                            writer.writerow([f"    {k}", v])
                    else:
                        writer.writerow([f"  {key}", value])
                writer.writerow([])

        # Write list sections (top_posts, trending_signals, authors, etc.)
        for section_key in ["top_posts", "trending_signals", "keywords", "authors"]:
            items = content.get(section_key)
            if not items:
                continue
            if isinstance(items, list) and items:
                writer.writerow([section_key.replace("_", " ").title()])
                # Use first item's keys as headers
                if isinstance(items[0], dict):
                    headers = list(items[0].keys())
                    writer.writerow(headers)
                    for item in items:
                        writer.writerow([item.get(h, "") for h in headers])
                else:
                    for item in items:
                        writer.writerow([item])
                writer.writerow([])

        return output.getvalue()

    @action(detail=False, methods=["get"])
    def recent(self, request):
        """Get recently generated reports."""
        limit = int_param(request.query_params, "limit", 10, 1, 50)
        reports = self.get_queryset().filter(
            status=Report.Status.COMPLETED
        )[:limit]

        serializer = ReportListSerializer(reports, many=True)
        return Response(serializer.data)


class KeywordFrequencyView(views.APIView):
    """
    Keyword frequency analytics endpoint.

    Returns keyword frequency analysis with trends.

    Permissions: Viewer+
    """

    permission_classes = [IsAuthenticated, IsViewer]

    def get(self, request):
        """Get keyword frequency data."""
        days = int_param(request.query_params, "days", 7, 1, 90)
        limit = int_param(request.query_params, "limit", 20, 1, 100)

        data = DashboardAggregator.get_keyword_frequency(days=days, limit=limit)
        return Response(data)


class PlatformDistributionView(views.APIView):
    """
    Platform distribution analytics endpoint.

    Returns platform distribution with daily breakdown.

    Permissions: Viewer+
    """

    permission_classes = [IsAuthenticated, IsViewer]

    def get(self, request):
        """Get platform distribution data."""
        days = int_param(request.query_params, "days", 7, 1, 90)

        data = DashboardAggregator.get_platform_distribution(days=days)
        return Response(data)


class EngagementMetricsView(views.APIView):
    """
    Engagement metrics analytics endpoint.

    Returns engagement metrics over time.

    Permissions: Viewer+
    """

    permission_classes = [IsAuthenticated, IsViewer]

    def get(self, request):
        """Get engagement metrics data."""
        days = int_param(request.query_params, "days", 7, 1, 90)

        data = DashboardAggregator.get_engagement_metrics(days=days)
        return Response(data)


class TopAuthorsView(views.APIView):
    """
    Top authors/influencers analytics endpoint.

    Returns top authors by engagement.

    Permissions: Viewer+
    """

    permission_classes = [IsAuthenticated, IsViewer]

    def get(self, request):
        """Get top authors data."""
        days = int_param(request.query_params, "days", 7, 1, 90)
        limit = int_param(request.query_params, "limit", 20, 1, 100)

        data = DashboardAggregator.get_top_authors(days=days, limit=limit)
        return Response(data)


class ContentTimelineView(views.APIView):
    """
    Content timeline analytics endpoint.

    Returns content creation timeline.

    Permissions: Viewer+
    """

    permission_classes = [IsAuthenticated, IsViewer]

    def get(self, request):
        """Get content timeline data."""
        days = int_param(request.query_params, "days", 7, 1, 90)
        interval = request.query_params.get("interval", "day")
        if interval not in ["hour", "day"]:
            interval = "day"

        data = DashboardAggregator.get_content_timeline(days=days, interval=interval)
        return Response(data)

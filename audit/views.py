"""
The audit trail API, for Administrators only:
    GET /api/v1/audit/events/          filtered, paginated (page_size up to 200)
    GET /api/v1/audit/events/{id}/
    GET /api/v1/audit/events/export/   the same filters as CSV (recorded in the audit trail itself)
Filters: actor (email contains), action (contains), outcome, target_id, date_from / date_to (YYYY-MM-DD, UTC).
"""
import csv
from datetime import datetime, time, timedelta

from django.http import StreamingHttpResponse
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated

from common.csvsafe import safe_cell
from users.permissions import IsAdministrator

from .models import AuditEvent
from .serializers import AuditEventSerializer

EXPORT_LIMIT = 100_000
CSV_COLUMNS = ["occurred_at", "actor_email", "action", "outcome", "method", "path", "status_code",
               "target_type", "target_id", "ip_address", "user_agent"]


class AuditPagination(PageNumberPagination):
    page_size = 50
    page_size_query_param = "page_size"
    max_page_size = 200


def _parse_day(value, name):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError({name: "Use YYYY-MM-DD."})


def _csv_safe(value):
    """A spreadsheet must not run a cell as a formula (common.csvsafe)."""
    return safe_cell("" if value is None else str(value))


class _Echo:
    def write(self, value):
        return value


class AuditEventViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AuditEventSerializer
    permission_classes = [IsAuthenticated, IsAdministrator]
    pagination_class = AuditPagination
    filter_backends = []  # filtered explicitly below

    def get_queryset(self):
        qs = AuditEvent.objects.all()
        params = self.request.query_params
        if params.get("actor"):
            qs = qs.filter(actor_email__icontains=params["actor"])
        if params.get("action"):
            qs = qs.filter(action__icontains=params["action"])
        if params.get("outcome"):
            if params["outcome"] not in AuditEvent.Outcome.values:
                raise ValidationError({"outcome": f"One of {', '.join(AuditEvent.Outcome.values)}."})
            qs = qs.filter(outcome=params["outcome"])
        if params.get("target_id"):
            qs = qs.filter(target_id=params["target_id"])
        tz = timezone.get_current_timezone()
        if params.get("date_from"):
            start = _parse_day(params["date_from"], "date_from")
            qs = qs.filter(occurred_at__gte=timezone.make_aware(datetime.combine(start, time.min), tz))
        if params.get("date_to"):
            end = _parse_day(params["date_to"], "date_to") + timedelta(days=1)
            qs = qs.filter(occurred_at__lt=timezone.make_aware(datetime.combine(end, time.min), tz))
        return qs.order_by("-occurred_at")

    @action(detail=False, methods=["get"])
    def export(self, request):
        events = self.get_queryset().values_list(*CSV_COLUMNS)[:EXPORT_LIMIT]
        writer = csv.writer(_Echo())

        def rows():
            yield writer.writerow(CSV_COLUMNS)
            for event in events.iterator(chunk_size=2000):
                yield writer.writerow([_csv_safe(v) for v in event])

        stamp = timezone.now().strftime("%Y%m%dT%H%M%SZ")
        response = StreamingHttpResponse(rows(), content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="sentinel-audit-{stamp}.csv"'
        return response

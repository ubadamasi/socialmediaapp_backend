"""
Query and path parameters, read strictly: a malformed value is the client's mistake (HTTP 400 naming the parameter),
never a server error. The DAST API scan of 22 November 2026 (C-03) found list filters, lookups and analytics answering
HTTP 500 to values such as ``session_id=abc``, ``date_from=yesterday`` or ``days=x``.
"""
import uuid
from datetime import datetime, time

from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from rest_framework.exceptions import ValidationError


def uuid_value(value, name):
    """``value`` as a UUID (None when empty); HTTP 400 when it is not one."""
    if value in (None, ""):
        return None
    try:
        return uuid.UUID(str(value))
    except (TypeError, ValueError, AttributeError):
        raise ValidationError({name: "Must be a UUID."}) from None


def uuid_param(params, name):
    """The query parameter ``name`` as a UUID, or None when absent."""
    return uuid_value(params.get(name), name)


def int_param(params, name, default, minimum, maximum):
    """The query parameter ``name`` as a whole number, brought within [minimum, maximum]; ``default`` when absent."""
    raw = params.get(name)
    if raw in (None, ""):
        return default
    try:
        value = int(raw)
    except (TypeError, ValueError):
        raise ValidationError({name: "Must be a whole number."}) from None
    return min(max(value, minimum), maximum)


def date_param(params, name):
    """The query parameter ``name`` as a date (YYYY-MM-DD), or None when absent."""
    raw = params.get(name)
    if raw in (None, ""):
        return None
    try:
        value = parse_date(raw)
    except ValueError:  # well formed but impossible, such as 2026-02-31
        value = None
    if value is None:
        raise ValidationError({name: "Must be a date (YYYY-MM-DD)."})
    return value


def datetime_param(params, name):
    """The query parameter ``name`` as an aware date-time, or None when absent. ISO 8601 date-times and plain dates
    (meaning their midnight) are accepted; a value without a time zone is read in the platform's time zone."""
    raw = params.get(name)
    if raw in (None, ""):
        return None
    try:
        value = parse_datetime(raw)
        if value is None:
            day = parse_date(raw)
            value = datetime.combine(day, time.min) if day else None
    except ValueError:  # well formed but impossible
        value = None
    if value is None:
        raise ValidationError({name: "Must be a date (YYYY-MM-DD) or an ISO 8601 date-time."})
    return timezone.make_aware(value) if timezone.is_naive(value) else value

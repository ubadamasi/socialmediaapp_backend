"""Helpers shared by the services: turning the BeeSoft Social API's items into Sentinel's dataclasses."""
import logging
from datetime import datetime, timezone as dt_timezone
from typing import Any, Optional

from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime

from integrations.client import SERVICE_ID, SERVICE_NAME
from integrations.exceptions import APIResponseError

logger = logging.getLogger("sentinel.integrations.social_api")

MAX_ID = 255  # article_id / post_id columns
MAX_URL = 2000  # URL columns


def raw_data(request_id: str) -> dict:
    """What Sentinel keeps as an item's "raw" payload: which service answered, and under which request id."""
    return {"service": SERVICE_ID, "request_id": request_id}


def text(value: Any, limit: Optional[int] = None) -> str:
    """A text column's value: null becomes "", and text longer than the column is cut to fit."""
    if value is None:
        return ""
    value = str(value)
    return value[:limit] if limit else value


def optional_text(value: Any) -> Optional[str]:
    return None if value is None else str(value)


def url(value: Any) -> str:
    """A URL column's value: null, or a URL too long for the column, becomes ""."""
    value = text(value)
    return value if len(value) <= MAX_URL else ""


def count(value: Any) -> int:
    """A counter: a non-negative int (0 when missing or unreadable)."""
    try:
        number = int(value)
    except (TypeError, ValueError):
        return 0
    return max(number, 0)


def string_list(value: Any) -> list:
    return [str(v) for v in value if v is not None] if isinstance(value, list) else []


def usable_id(value: Any, what: str) -> Optional[str]:
    """An item id Sentinel can store, or None (the item is then dropped): never truncated, as that could merge items."""
    value = text(value)
    if not value or len(value) > MAX_ID:
        logger.warning("Dropped a %s with %s id", what, "no" if not value else "an over-long")
        return None
    return value


def parse_timestamp(value: Any, fallback: Optional[datetime] = None) -> datetime:
    """
    An aware datetime from an RFC 3339 timestamp (a date alone is read as midnight UTC; a time without an offset as
    UTC). Unreadable or missing values give `fallback`, or now.
    """
    parsed = None
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str) and value.strip():
        try:
            parsed = parse_datetime(value.strip())
            if parsed is None:
                day = parse_date(value.strip())
                parsed = datetime(day.year, day.month, day.day) if day else None
        except ValueError:
            parsed = None
    if parsed is None:
        return fallback or timezone.now()
    if timezone.is_naive(parsed):
        parsed = parsed.replace(tzinfo=dt_timezone.utc)
    return parsed


def optional_timestamp(value: Any) -> Optional[datetime]:
    return parse_timestamp(value) if value else None


def items(data: dict, key: str, request_id: str, capability: str) -> list:
    """The list under `key` of an answer, checked (lists are never null in the contract)."""
    values = data.get(key)
    if values is None:
        return []
    if not isinstance(values, list):
        raise APIResponseError(
            f"{SERVICE_NAME} returned an unreadable response ({capability}, request {request_id})",
            capability=capability, code="bad_response", detail=f"{key} is not a list", request_id=request_id,
        )
    return [value for value in values if isinstance(value, dict)]


def obj(data: dict, key: str, request_id: str, capability: str) -> dict:
    """The object under `key` of an answer, checked."""
    value = data.get(key)
    if not isinstance(value, dict):
        raise APIResponseError(
            f"{SERVICE_NAME} returned an unreadable response ({capability}, request {request_id})",
            capability=capability, code="bad_response", detail=f"{key} is not an object", request_id=request_id,
        )
    return value


def not_sent(capability: str, why: str) -> APIResponseError:
    """A request Sentinel refuses to send because the service would reject it (why: Sentinel's own fixed text)."""
    return APIResponseError(f"{SERVICE_NAME} {capability} request not sent: {why}", capability=capability,
                            code="invalid_request", reason="validation")

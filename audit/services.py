"""
Recording audit events.

    record("auth.login", request=request, actor=user, outcome=AuditEvent.Outcome.SUCCESS)

The middleware (audit.middleware) records API requests on its own; sign-in and MFA call record() directly because
they know more (the email tried, the MFA step). Recording never breaks the request it describes: a failure is logged
and the request carries on.
"""
import ipaddress
import logging

from django.conf import settings
from rest_framework.settings import api_settings

from .models import AuditEvent

logger = logging.getLogger("sentinel.audit")

# Changes are always recorded; reads only when data leaves the platform (downloads and exports).
WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
EXPORT_WORDS = ("download", "export")
# Sign-in and MFA record their own, richer events.
SELF_RECORDING_PREFIXES = ("/api/v1/auth/",)
TARGET_KWARGS = ("pk", "id", "session_id", "signal_id")


def client_ip(request):
    """
    The client's address as the edge saw it. Behind the front door and the gateway each proxy appends one
    X-Forwarded-For entry, so (as DRF's throttling does) the entry NUM_PROXIES from the end is the client's.
    """
    remote = request.META.get("REMOTE_ADDR")
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    num_proxies = api_settings.NUM_PROXIES
    candidate = remote
    if num_proxies and forwarded:
        addresses = [a.strip() for a in forwarded.split(",") if a.strip()]
        if addresses:
            candidate = addresses[-min(num_proxies, len(addresses))]
    try:
        return str(ipaddress.ip_address(candidate)) if candidate else None
    except ValueError:
        return None


def outcome_for(status_code):
    if status_code is None or status_code < 400:
        return AuditEvent.Outcome.SUCCESS
    if status_code in (401, 403):
        return AuditEvent.Outcome.DENIED
    return AuditEvent.Outcome.FAILURE


def describe(request):
    """
    (action, target_type, target_id) for a request: "<resource>.<action>" from the router's basename and the
    viewset action (flows.initiate, user.partial_update, reports.download), or the URL name and the HTTP verb for
    plain API views (session-export.get).
    """
    match = getattr(request, "resolver_match", None)
    if match is None:
        return f"unresolved.{request.method.lower()}", "", ""
    func = match.func
    initkwargs = getattr(func, "initkwargs", {}) or {}
    actions = getattr(func, "actions", None) or {}
    resource = initkwargs.get("basename") or match.url_name or "unknown"
    action = actions.get(request.method.lower()) or request.method.lower()
    target_id = ""
    for key in TARGET_KWARGS:
        if match.kwargs.get(key):
            target_id = str(match.kwargs[key])[:64]
            break
    return f"{resource}.{action}"[:100], resource[:64], target_id


def should_record(request):
    path = request.path
    if not path.startswith("/api/") or path.startswith(SELF_RECORDING_PREFIXES):
        return False
    if request.method in WRITE_METHODS:
        return True
    if request.method == "GET":
        action, _, _ = describe(request)
        return any(word in action for word in EXPORT_WORDS)
    return False


def _actor_fields(actor):
    if actor is not None and getattr(actor, "is_authenticated", False):
        return actor, (actor.email or "")[:254]
    return None, ""


def record(action, *, outcome, request=None, actor=None, actor_email=None, status_code=None,
           target_type="", target_id="", details=None):
    """Write one audit event. Never raises: a failure to record is logged instead."""
    try:
        user, email = _actor_fields(actor)
        if actor_email is not None and not email:
            email = actor_email[:254]
        event = AuditEvent(
            action=action[:100],
            outcome=outcome,
            actor=user,
            actor_email=email,
            status_code=status_code,
            target_type=target_type[:64],
            target_id=str(target_id)[:64] if target_id else "",
            details=details or {},
        )
        if request is not None:
            event.method = request.method[:10]
            event.path = request.path[:255]
            event.ip_address = client_ip(request)
            event.user_agent = request.META.get("HTTP_USER_AGENT", "")[:255]
        event.save()
        return event
    except Exception:  # noqa: BLE001 - auditing must never take the request down with it
        logger.exception("audit: could not record %s", action)
        return None


def record_request(request, response):
    """The middleware's event for one API request."""
    action, target_type, target_id = describe(request)
    details = {}
    if request.method == "GET" and request.GET:
        # Export filters, so the event says what was exported; never more than a few short values.
        details["query"] = {key: request.GET.get(key, "")[:100] for key in list(request.GET.keys())[:20]}
    return record(
        action,
        outcome=outcome_for(response.status_code),
        request=request,
        actor=getattr(request, "user", None),
        status_code=response.status_code,
        target_type=target_type,
        target_id=target_id,
        details=details,
    )


def retention_days():
    """Days audit events are kept: AUDIT_RETENTION_DAYS, never fewer than 366 (the 12-month requirement)."""
    return max(int(getattr(settings, "AUDIT_RETENTION_DAYS", 400)), 366)

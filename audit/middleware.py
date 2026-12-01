"""
Records every state-changing API request, and every download or export, in the audit trail (audit.services).

It runs after the view, so the user DRF authenticated from the JWT is on the request, along with the response
status (401/403 become "denied" events, other errors "failure").
"""
import logging

from .services import record_request, should_record

logger = logging.getLogger("sentinel.audit")


class AuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            if should_record(request):
                record_request(request, response)
        except Exception:  # noqa: BLE001 - auditing must never take the request down with it
            logger.exception("audit: could not record %s %s", request.method, request.path)
        return response

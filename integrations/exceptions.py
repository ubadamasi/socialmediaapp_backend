"""
Errors of the integration layer: one neutral hierarchy for calls to the BeeSoft Social API.

IntegrationError is the same class object as common.exceptions.IntegrationError (re-exported here), so code that catches
either name catches every error below. str(e) is always Sentinel's own neutral text (see integrations.client); the
service's free text is only in e.detail and the logs.
"""
from typing import Optional

from common.exceptions import IntegrationError


class SocialApiError(IntegrationError):
    """
    A call to the BeeSoft Social API failed.

    Attributes (besides IntegrationError's message, detail, request_id and code):
        capability: The capability called: "news", "social", "ai", "scraping" or "status".
        status_code: The HTTP status, when the service answered.
        reason: The service's reason code (e.g. "validation"), when it gave one.
    """
    default_code = "integration_error"

    def __init__(
        self,
        message: str,
        *,
        capability: Optional[str] = None,
        status_code: Optional[int] = None,
        code: Optional[str] = None,
        reason: Optional[str] = None,
        detail: Optional[str] = None,
        request_id: Optional[str] = None,
        original_error: Optional[Exception] = None,
    ):
        self.capability = capability
        self.status_code = status_code
        self.reason = reason
        super().__init__(
            message,
            provider=capability,
            original_error=original_error,
            code=code,
            detail=detail,
            request_id=request_id,
        )


class ServiceConfigurationError(SocialApiError):
    """The service is not configured in this deployment (URL or client key missing or invalid)."""
    default_code = "not_configured"


class ServiceAuthError(SocialApiError):
    """The service refused this deployment's client key or address (401, or 403 other than capability_disabled)."""
    default_code = "unauthorized"


class CapabilityDisabledError(SocialApiError):
    """The capability is switched off, or not granted to this deployment's client key."""
    default_code = "capability_disabled"


class RateLimitError(SocialApiError):
    """A rate limit or quota was reached (the client's own, or the service's upstream one)."""
    default_code = "rate_limited"

    def __init__(self, message: str, *, retry_after: Optional[int] = None, **kwargs):
        self.retry_after = retry_after
        super().__init__(message, **kwargs)


class APIResponseError(SocialApiError):
    """The service rejected the request, failed internally, or returned something Sentinel cannot read."""
    default_code = "bad_response"


class ServiceUnavailableError(SocialApiError):
    """The service, or the service behind it, could not be reached or is temporarily unavailable."""
    default_code = "unavailable"


class ServiceTimeoutError(SocialApiError):
    """No answer in time: Sentinel's own timeout, or the service's upstream deadline."""
    default_code = "timeout"


__all__ = [
    "IntegrationError",
    "SocialApiError",
    "ServiceConfigurationError",
    "ServiceAuthError",
    "CapabilityDisabledError",
    "RateLimitError",
    "APIResponseError",
    "ServiceUnavailableError",
    "ServiceTimeoutError",
]

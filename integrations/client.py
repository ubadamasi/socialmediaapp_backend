"""
HTTP client for the BeeSoft Social API, the one external service Sentinel calls for news, social search, AI analysis
and scraping. One URL and one client key (settings BEESOFT_SOCIAL_API_URL and BEESOFT_SOCIAL_API_KEY).

The contract (paths, fields, error envelope) is the service's docs/openapi.json; its examples are copied into
integrations/tests/contract/ and the tests parse them.

- Every call sends `Authorization: Bearer <key>`, a fresh `X-Request-ID` and `User-Agent: project-sentinel/<version>`.
- Errors are mapped by the envelope's `code` first, then by HTTP status, into integrations.exceptions. str(e) is built
  here from a fixed, neutral vocabulary; the service's own text goes only to e.detail and the log.
- Retried, after 5 s and then 10 s: failures that never reached the service (connection errors, and 502/503/504
  answered by the front door, with no service error envelope), and the service's own short refusals, which it gives
  before calling any upstream: 503 upstream_unavailable/busy (every AI slot taken) and 429 rate_limited/client_quota
  (this client's rate), when their Retry-After is at most 30 s; those wait max(Retry-After, the delay). Any other
  answer carrying the service's envelope is never retried (daily_quota and upstream_rate_limited included): the
  service already retries its upstreams within its own deadline.
- Request bodies, responses and the key are never logged.
"""
import json
import logging
import os
import re
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

import httpx
from django.conf import settings as django_settings

from .exceptions import (
    APIResponseError,
    CapabilityDisabledError,
    RateLimitError,
    ServiceAuthError,
    ServiceConfigurationError,
    ServiceTimeoutError,
    ServiceUnavailableError,
    SocialApiError,
)

logger = logging.getLogger("sentinel.integrations.social_api")

SERVICE_ID = "beesoft-social-api"  # machine id, stored with records
SERVICE_NAME = "BeeSoft Social API"  # the name in messages and docs

# Seconds. Sentinel's timeouts are the service's own time budget plus 30 s (news 45, social 35, AI 300, scraping 180),
# so the service always answers, with its own error if need be, before Sentinel gives up.
DEFAULT_TIMEOUT = 75.0
DEFAULT_AI_TIMEOUT = 330.0
DEFAULT_SCRAPING_TIMEOUT = 210.0
STATUS_TIMEOUT = 5.0
CONNECT_TIMEOUT = 5.0
RETRY_DELAYS = (5.0, 10.0)  # waits before the 2nd and 3rd attempt of a retried call
DEFAULT_RETRY_AFTER = 60
# The service's own short refusals, (code, reason), answered before it calls any upstream: retrying them is safe.
SHORT_REFUSALS = frozenset({("upstream_unavailable", "busy"), ("rate_limited", "client_quota")})
MAX_REFUSAL_WAIT = 30  # seconds; a refusal asking for a longer wait (or naming none) is passed on at once

CAPABILITIES = ("news", "social", "ai", "scraping")

# Error codes of the contract, and the exception each one becomes.
ERROR_CODES = {
    "invalid_request": APIResponseError,
    "payload_too_large": APIResponseError,
    "unauthorized": ServiceAuthError,
    "forbidden": ServiceAuthError,
    "capability_disabled": CapabilityDisabledError,
    "not_found": APIResponseError,
    "rate_limited": RateLimitError,
    "upstream_rate_limited": RateLimitError,
    "internal_error": APIResponseError,
    "upstream_error": APIResponseError,
    "upstream_unavailable": ServiceUnavailableError,
    "upstream_timeout": ServiceTimeoutError,
}
# Reason codes of the contract (its Reason enum). Only these, and the codes above, are repeated in str(e); anything
# else the service sends is kept in e.detail and the log only.
KNOWN_REASONS = frozenset({
    "malformed_json", "validation", "unsupported_schema", "unknown_model", "content_blocked",
    "upstream_rejected_request", "method_not_allowed", "ip_not_allowed", "not_granted", "switched_off", "no_result",
    "unknown_route", "client_quota", "daily_quota", "quota_exhausted", "invalid_output", "output_blocked",
    "output_truncated", "model_unavailable", "filter_rejected", "bad_response", "not_configured",
    "upstream_auth_failed", "unreachable", "busy", "attempt_timeout", "budget_exceeded",
})
EDGE_RETRY_STATUSES = (502, 503, 504)

_REQUEST_ID_RE = re.compile(r"[A-Za-z0-9._-]{1,64}")
_VERSION_RE = re.compile(r"[A-Za-z0-9._+-]{1,40}")
_MAX_DETAIL = 300


@dataclass(frozen=True)
class ClientSettings:
    """Where the service is and how long to wait for it. The key is never shown in repr, logs or messages."""
    base_url: str
    api_key: str = field(repr=False)
    timeout: float = DEFAULT_TIMEOUT
    ai_timeout: float = DEFAULT_AI_TIMEOUT
    scraping_timeout: float = DEFAULT_SCRAPING_TIMEOUT
    version: str = "dev"

    def timeout_for(self, capability: str) -> float:
        """Read timeout of a call to this capability."""
        if capability == "ai":
            return self.ai_timeout
        if capability == "scraping":
            return self.scraping_timeout
        if capability == "status":
            return STATUS_TIMEOUT
        return self.timeout

    @classmethod
    def from_django(cls) -> "ClientSettings":
        """The settings of this deployment. Raises ServiceConfigurationError when the URL or key is missing."""
        url = str(getattr(django_settings, "BEESOFT_SOCIAL_API_URL", "") or "").strip()
        key = str(getattr(django_settings, "BEESOFT_SOCIAL_API_KEY", "") or "").strip()
        if not url or not key:
            raise ServiceConfigurationError(
                f"{SERVICE_NAME} is not configured (BEESOFT_SOCIAL_API_URL, BEESOFT_SOCIAL_API_KEY)")
        if not re.match(r"https?://[^/\s]+", url):
            raise ServiceConfigurationError(f"{SERVICE_NAME} is not configured: BEESOFT_SOCIAL_API_URL must be an "
                                            "http(s) URL")
        version = os.environ.get("SENTINEL_VERSION") or str(getattr(django_settings, "SENTINEL_VERSION", "") or "")
        return cls(
            base_url=url.rstrip("/"),
            api_key=key,
            timeout=_seconds(getattr(django_settings, "BEESOFT_SOCIAL_API_TIMEOUT", None), DEFAULT_TIMEOUT),
            ai_timeout=_seconds(getattr(django_settings, "BEESOFT_SOCIAL_API_AI_TIMEOUT", None), DEFAULT_AI_TIMEOUT),
            scraping_timeout=_seconds(getattr(django_settings, "BEESOFT_SOCIAL_API_SCRAPING_TIMEOUT", None),
                                      DEFAULT_SCRAPING_TIMEOUT),
            version=version if _VERSION_RE.fullmatch(version) else "dev",
        )


def _seconds(value: Any, default: float) -> float:
    try:
        seconds = float(value)
    except (TypeError, ValueError):
        return default
    return seconds if seconds > 0 else default


@dataclass
class ApiResult:
    """A successful answer: the JSON object and the request id it was answered under."""
    data: dict
    request_id: str
    status_code: int = 200


class SocialApiClient:
    """
    Synchronous client for the BeeSoft Social API. Thread-safe; one per process via get_client().

    transport and sleep are for tests (integrations.testing.fake_social_api).
    """

    def __init__(
        self,
        settings: ClientSettings,
        *,
        transport: Optional[httpx.BaseTransport] = None,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.settings = settings
        self._sleep = sleep
        self._http = httpx.Client(
            base_url=settings.base_url + "/",
            headers={
                "Authorization": f"Bearer {settings.api_key}",
                "Accept": "application/json",
                "User-Agent": f"project-sentinel/{settings.version}",
            },
            timeout=httpx.Timeout(settings.timeout, connect=CONNECT_TIMEOUT),
            follow_redirects=False,
            transport=transport,
        )

    def __repr__(self) -> str:
        return f"<SocialApiClient {self.settings.base_url}>"

    def close(self) -> None:
        self._http.close()

    # ------------------------------------------------------------------ #
    # Calls
    # ------------------------------------------------------------------ #

    def post(self, path: str, body: dict, *, capability: str) -> ApiResult:
        """POST a JSON body (keys whose value is None are left out: the service rejects unknown and null keys)."""
        payload = {key: value for key, value in body.items() if value is not None}
        content = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
        return self._call("POST", path, capability=capability, content=content)

    def get(self, path: str, *, capability: str, retry: bool = True) -> ApiResult:
        return self._call("GET", path, capability=capability, retry=retry)

    def status(self) -> dict:
        """
        GET /v1/status: the service's version and the state of each capability for this client. One attempt with a
        5 s timeout (a health check must answer quickly, so it is not retried).
        """
        return self.get("/v1/status", capability="status", retry=False).data

    def _call(self, method: str, path: str, *, capability: str, content: Optional[bytes] = None,
              retry: bool = True) -> ApiResult:
        request_id = uuid.uuid4().hex
        read_timeout = self.settings.timeout_for(capability)
        timeout = httpx.Timeout(read_timeout, connect=CONNECT_TIMEOUT)
        headers = {"X-Request-ID": request_id}
        if content is not None:
            headers["Content-Type"] = "application/json"
        attempts = len(RETRY_DELAYS) + 1 if retry else 1
        started = time.monotonic()

        for attempt in range(1, attempts + 1):
            try:
                response = self._http.request(method, path, content=content, headers=headers, timeout=timeout)
            except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
                # Never reached the service: safe to retry, even a POST.
                if attempt < attempts:
                    self._retry_wait(method, path, attempt, f"connection failed ({type(exc).__name__})")
                    continue
                self._log_failure(method, path, None, "unreachable", None, request_id, type(exc).__name__)
                raise ServiceUnavailableError(
                    f"{SERVICE_NAME} is unreachable ({capability}, {_attempts(attempts)}, request {request_id})",
                    capability=capability, code="unreachable", detail=type(exc).__name__,
                    request_id=request_id, original_error=exc,
                ) from exc
            except httpx.TimeoutException as exc:
                self._log_failure(method, path, None, "timeout", None, request_id, type(exc).__name__)
                raise ServiceTimeoutError(
                    f"{SERVICE_NAME} did not answer within {read_timeout:g} s ({capability}, request {request_id})",
                    capability=capability, code="timeout", detail=type(exc).__name__,
                    request_id=request_id, original_error=exc,
                ) from exc
            except httpx.HTTPError as exc:
                self._log_failure(method, path, None, "connection_error", None, request_id, type(exc).__name__)
                raise ServiceUnavailableError(
                    f"{SERVICE_NAME} connection failed ({capability}, request {request_id})",
                    capability=capability, code="connection_error", detail=type(exc).__name__,
                    request_id=request_id, original_error=exc,
                ) from exc

            rid = _echoed_request_id(response, request_id)
            envelope = _error_envelope(response) if response.status_code >= 400 else None
            if response.status_code in EDGE_RETRY_STATUSES and envelope is None:
                # Answered by the front door, not the service (a redeploy gap, the service down): retry.
                if attempt < attempts:
                    self._retry_wait(method, path, attempt, f"HTTP {response.status_code} without a service answer")
                    continue
                raise self._edge_error(method, path, capability, response.status_code, rid, attempts)
            if response.status_code >= 400:
                wait = _short_refusal_wait(response, envelope)
                if wait is not None and attempt < attempts:
                    self._retry_wait(method, path, attempt, f"HTTP {response.status_code} {envelope['code']}/"
                                     f"{envelope['reason']} (retry after {wait} s)", at_least=wait)
                    continue
                raise self._service_error(method, path, capability, response, envelope, rid)
            if not 200 <= response.status_code < 300:
                raise self._unreadable(method, path, capability, response.status_code, rid, "unexpected status")
            try:
                data = response.json()
            except ValueError:
                data = None
            if not isinstance(data, dict):
                raise self._unreadable(method, path, capability, response.status_code, rid, "not a JSON object")
            logger.debug("%s %s -> %s in %.0f ms (request %s)", method, path, response.status_code,
                         (time.monotonic() - started) * 1000, rid)
            return ApiResult(data=data, request_id=rid, status_code=response.status_code)
        raise AssertionError("unreachable")  # pragma: no cover - the loop always returns or raises

    # ------------------------------------------------------------------ #
    # Errors
    # ------------------------------------------------------------------ #

    def _retry_wait(self, method: str, path: str, attempt: int, why: str, at_least: float = 0) -> None:
        delay = max(float(at_least), RETRY_DELAYS[attempt - 1])
        logger.warning("%s %s: %s; retrying in %g s (attempt %d)", method, path, why, delay, attempt + 1)
        self._sleep(delay)

    def _edge_error(self, method, path, capability, status, rid, attempts) -> SocialApiError:
        self._log_failure(method, path, status, "unavailable", None, rid, "no service error envelope")
        error_class = ServiceTimeoutError if status == 504 else ServiceUnavailableError
        return error_class(
            f"{SERVICE_NAME} is unavailable ({capability}, HTTP {status} from the front door, {_attempts(attempts)}, "
            f"request {rid})",
            capability=capability, status_code=status, code="unavailable", request_id=rid,
        )

    def _unreadable(self, method, path, capability, status, rid, why) -> APIResponseError:
        self._log_failure(method, path, status, "bad_response", None, rid, why)
        return APIResponseError(
            f"{SERVICE_NAME} returned an unreadable response ({capability}, HTTP {status}, request {rid})",
            capability=capability, status_code=status, code="bad_response", detail=why, request_id=rid,
        )

    def _service_error(self, method, path, capability, response, envelope, rid) -> SocialApiError:
        status = response.status_code
        error = envelope or {}
        raw_code, raw_reason = error.get("code"), error.get("reason")
        # Only the contract's own codes reach str(e), e.code and e.reason; anything else goes to e.detail and the log.
        code = raw_code if isinstance(raw_code, str) and raw_code in ERROR_CODES else None
        reason = raw_reason if isinstance(raw_reason, str) and raw_reason in KNOWN_REASONS else None
        message = error.get("message")
        detail = message[:_MAX_DETAIL] if isinstance(message, str) else None
        if not envelope:
            detail = "no service error envelope"
        else:
            unknown = [f"{name} {_raw(value)}" for name, value, known in (("code", raw_code, code),
                                                                         ("reason", raw_reason, reason))
                       if value not in (None, "") and known is None]
            if unknown:
                detail = f"unrecognised {', '.join(unknown)}" + (f": {detail}" if detail else "")
        error_class = ERROR_CODES.get(code) or _class_for_status(status)
        label = "/".join(part for part in (code or error_class.default_code, reason) if part)
        self._log_failure(method, path, status, code or _raw(raw_code), reason or _raw(raw_reason), rid, detail)
        common = dict(capability=capability, status_code=status, code=code or error_class.default_code,
                      reason=reason, detail=detail, request_id=rid)

        if error_class is ServiceAuthError:
            text = f"{SERVICE_NAME} refused this deployment's client key or address"
        elif error_class is CapabilityDisabledError:
            text = f"{SERVICE_NAME}: {capability} is not enabled for this deployment"
        elif error_class is RateLimitError:
            retry_after = _retry_after(response, error)
            return RateLimitError(
                f"{SERVICE_NAME} rate limit reached ({capability}, {label}, retry after {retry_after} s, "
                f"request {rid})",
                retry_after=retry_after, **common,
            )
        elif error_class is ServiceUnavailableError:
            text = f"{SERVICE_NAME}: the {capability} service is temporarily unavailable"
        elif error_class is ServiceTimeoutError:
            text = f"{SERVICE_NAME}: the {capability} service did not answer in time"
        elif 400 <= status < 500:
            text = f"{SERVICE_NAME} rejected the {capability} request"
        else:
            text = f"{SERVICE_NAME} {capability} request failed"
        return error_class(f"{text} ({label}, HTTP {status}, request {rid})", **common)

    @staticmethod
    def _log_failure(method, path, status, code, reason, rid, detail) -> None:
        logger.warning("%s %s failed: HTTP %s, code %s, reason %s, request %s: %s", method, path,
                       status if status is not None else "-", code or "-", reason or "-", rid, detail or "-")


def _raw(value: Any) -> Optional[str]:
    """A value the service sent, quoted and shortened for e.detail and the log (never for str(e))."""
    if value in (None, ""):
        return None
    return json.dumps(value, ensure_ascii=True)[:80]


def _attempts(count: int) -> str:
    return "1 attempt" if count == 1 else f"{count} attempts"


def _class_for_status(status: int) -> type:
    if status in (401, 403):
        return ServiceAuthError
    if status == 429:
        return RateLimitError
    if status in (502, 503):
        return ServiceUnavailableError
    if status == 504:
        return ServiceTimeoutError
    return APIResponseError


def _error_envelope(response: httpx.Response) -> Optional[dict]:
    """The service's {"error": {"code": ...}} object, or None when the body is not one (e.g. a front-door page)."""
    try:
        body = response.json()
    except ValueError:
        return None
    error = body.get("error") if isinstance(body, dict) else None
    if isinstance(error, dict) and isinstance(error.get("code"), str) and error["code"]:
        return error
    return None


def _echoed_request_id(response: httpx.Response, sent: str) -> str:
    echoed = response.headers.get("X-Request-ID", "")
    return echoed if _REQUEST_ID_RE.fullmatch(echoed) else sent


def _short_refusal_wait(response: httpx.Response, envelope: Optional[dict]) -> Optional[int]:
    """
    The seconds the service asks to wait before retrying one of its short refusals (SHORT_REFUSALS), or None when the
    answer is not one, or asks for more than MAX_REFUSAL_WAIT (no Retry-After counts as DEFAULT_RETRY_AFTER).
    """
    reason = envelope.get("reason") if envelope else None
    if not isinstance(reason, str) or (envelope["code"], reason) not in SHORT_REFUSALS:
        return None
    retry_after = _retry_after(response, envelope)
    return retry_after if retry_after <= MAX_REFUSAL_WAIT else None


def _retry_after(response: httpx.Response, error: dict) -> int:
    for value in (response.headers.get("Retry-After"), error.get("retry_after")):
        try:
            seconds = int(value)
        except (TypeError, ValueError):
            continue
        if 0 <= seconds <= 86400:
            return seconds
    return DEFAULT_RETRY_AFTER


# ---------------------------------------------------------------------- #
# One client per process
# ---------------------------------------------------------------------- #

_lock = threading.Lock()
_client: Optional[SocialApiClient] = None


def get_client() -> SocialApiClient:
    """
    The process-wide client, built from the current settings (and rebuilt when they change). Raises
    ServiceConfigurationError when the service is not configured.
    """
    global _client
    settings = ClientSettings.from_django()
    with _lock:
        if _client is None or _client.settings != settings:
            # A replaced client is not closed here: another thread may still be using it.
            _client = SocialApiClient(settings)
        return _client


def reset_client() -> None:
    """Drop (and close) the process-wide client; the next get_client() builds a new one."""
    global _client
    with _lock:
        client, _client = _client, None
    if client is not None:
        client.close()

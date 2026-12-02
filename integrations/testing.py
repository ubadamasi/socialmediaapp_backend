"""
Test helpers: a SocialApiClient whose calls go to an in-process handler (httpx.MockTransport), never the network.

    def handler(request):
        return contract_example("news-latest.response.json")   # a dict: a 200 JSON answer

    client = fake_social_api(handler)
    articles = NewsService(client).fetch_latest()

To give the flow steps a fake service, patch `integrations.client.get_client` (ProviderRegistry calls it):

    with mock.patch("integrations.client.get_client", return_value=fake_social_api(handler)): ...

The handler may return an httpx.Response, a dict (200 JSON), or (status, dict). Answers built here echo the request's
X-Request-ID, as the service does. Retry waits are skipped unless a `sleep` is given.
"""
import json
from pathlib import Path
from typing import Callable, Optional

import httpx

from .client import ClientSettings, SocialApiClient

CONTRACT_DIR = Path(__file__).resolve().parent / "tests" / "contract"
TEST_SETTINGS = ClientSettings(base_url="https://social-api.test", api_key="bsa_test-key-not-a-secret")


def fake_social_api(
    handler: Callable[[httpx.Request], object],
    *,
    sleep: Optional[Callable[[float], None]] = None,
    settings: ClientSettings = TEST_SETTINGS,
) -> SocialApiClient:
    """A client whose requests are answered by handler(request)."""
    def respond(request: httpx.Request) -> httpx.Response:
        answer = handler(request)
        if isinstance(answer, httpx.Response):
            return answer
        status, body = answer if isinstance(answer, tuple) else (200, answer)
        return json_response(body, status, request)

    return SocialApiClient(settings, transport=httpx.MockTransport(respond), sleep=sleep or (lambda seconds: None))


def json_response(body, status: int = 200, request: Optional[httpx.Request] = None, **headers) -> httpx.Response:
    """A JSON answer as the service gives it (echoing the request id)."""
    if request is not None and "X-Request-ID" in request.headers:
        headers.setdefault("X-Request-ID", request.headers["X-Request-ID"])
    return httpx.Response(status, json=body, headers={key.replace("_", "-"): value for key, value in headers.items()})


def error_response(code: str, status: int, request: Optional[httpx.Request] = None, *, reason: Optional[str] = None,
                   message: str = "An error occurred.", retry_after: Optional[int] = None) -> httpx.Response:
    """An answer carrying the service's error envelope."""
    body = {"error": {"code": code, "reason": reason, "message": message, "retry_after": retry_after,
                      "request_id": request.headers.get("X-Request-ID", "") if request is not None else "",
                      "details": None}}
    return json_response(body, status, request)


def front_door_page(status: int = 502) -> httpx.Response:
    """An answer from the proxy in front of the service: an HTML page, no service error envelope."""
    return httpx.Response(status, text="<html><body>Bad Gateway</body></html>", headers={"Content-Type": "text/html"})


def refuse_connection(request: httpx.Request):
    """A handler that behaves as if nothing listens at the service's address."""
    raise httpx.ConnectError("connection refused", request=request)


def sent_json(request: httpx.Request) -> dict:
    """The JSON body a request carried."""
    return json.loads(request.content.decode("utf-8"))


def contract_example(name: str) -> dict:
    """One of the service's contract examples (integrations/tests/contract/, copied from the service's docs)."""
    return json.loads((CONTRACT_DIR / name).read_text(encoding="utf-8"))

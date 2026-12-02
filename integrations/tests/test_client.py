"""
The BeeSoft Social API client: headers, error mapping, retries (front door and the service's short refusals only),
timeouts, and no leaks of key or text.
"""
import os
import re
from unittest import mock

import httpx
from django.test import SimpleTestCase, override_settings

import common.exceptions
from integrations import client as social_api
from integrations.client import ClientSettings, SocialApiClient, get_client, reset_client
from integrations.exceptions import (
    APIResponseError,
    CapabilityDisabledError,
    IntegrationError,
    RateLimitError,
    ServiceAuthError,
    ServiceConfigurationError,
    ServiceTimeoutError,
    ServiceUnavailableError,
)
from integrations.testing import TEST_SETTINGS, contract_example, error_response, fake_social_api, json_response, \
    sent_json

KEY = TEST_SETTINGS.api_key
# The exception each contract error code becomes.
EXPECTED = {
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
CONFIGURED = dict(BEESOFT_SOCIAL_API_URL="https://social-api.test", BEESOFT_SOCIAL_API_KEY=KEY)


def edge_page(status):
    """A front-door answer: no service envelope."""
    return httpx.Response(status, text="<html><body>Bad Gateway</body></html>", headers={"Content-Type": "text/html"})


class Recorder:
    """A handler answering from a list (one answer per call; the last repeats) and recording the requests."""

    def __init__(self, *answers):
        self.answers, self.requests, self.sleeps = list(answers), [], []

    def __call__(self, request):
        self.requests.append(request)
        answer = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        if isinstance(answer, Exception):
            raise answer
        return answer(request) if callable(answer) else answer

    def client(self, settings=TEST_SETTINGS):
        return fake_social_api(self, sleep=self.sleeps.append, settings=settings)


class RequestTests(SimpleTestCase):
    def test_headers_url_and_body(self):
        rec = Recorder({"items": [], "count": 0})
        client = rec.client(ClientSettings(base_url="https://social-api.test/prefix", api_key=KEY, version="1.2.3"))
        client.post("/v1/news/latest", {"country": "ng", "category": None, "limit": 5}, capability="news")
        client.post("/v1/news/latest", {"country": "ng"}, capability="news")
        first, second = rec.requests
        self.assertEqual(str(first.url), "https://social-api.test/prefix/v1/news/latest")
        self.assertEqual(first.method, "POST")
        self.assertEqual(first.headers["Authorization"], f"Bearer {KEY}")
        self.assertEqual(first.headers["Accept"], "application/json")
        self.assertEqual(first.headers["Content-Type"], "application/json")
        self.assertEqual(first.headers["User-Agent"], "project-sentinel/1.2.3")
        self.assertRegex(first.headers["X-Request-ID"], r"^[0-9a-f]{32}$")
        self.assertNotEqual(first.headers["X-Request-ID"], second.headers["X-Request-ID"])
        self.assertEqual(sent_json(first), {"country": "ng", "limit": 5})  # None values are left out

    def test_the_echoed_request_id_is_used(self):
        rec = Recorder(lambda request: json_response({"ok": True}, X_Request_ID="from-the-service.1"))
        result = rec.client().get("/v1/status", capability="status")
        self.assertEqual(result.request_id, "from-the-service.1")
        self.assertEqual(result.data, {"ok": True})

    def test_an_unusable_echoed_request_id_is_ignored(self):
        rec = Recorder(lambda request: json_response({"ok": True}, X_Request_ID="no spaces allowed"))
        result = rec.client().get("/v1/status", capability="status")
        self.assertEqual(result.request_id, rec.requests[0].headers["X-Request-ID"])

    def test_status_reads_the_contract_example(self):
        rec = Recorder(contract_example("status.response.json"))
        status = rec.client().status()
        self.assertEqual(rec.requests[0].method, "GET")
        self.assertEqual(rec.requests[0].url.path, "/v1/status")
        self.assertEqual(status["capabilities"]["scraping"]["status"], "disabled")
        self.assertEqual(status["version"], "1.0.0")

    def test_timeouts_per_capability(self):
        rec = Recorder({})
        client = rec.client()
        for capability in ("news", "social", "ai", "scraping"):
            client.post("/v1/x", {}, capability=capability)
        client.status()
        reads = [r.extensions["timeout"]["read"] for r in rec.requests]
        connects = {r.extensions["timeout"]["connect"] for r in rec.requests}
        self.assertEqual(reads, [75, 75, 330, 210, 5])
        self.assertEqual(connects, {5})


class ErrorMappingTests(SimpleTestCase):
    def errors(self):
        index = contract_example("index.json")
        return [(name, meta) for name, meta in sorted(index.items()) if meta["kind"] == "error"]

    def test_every_contract_error_code_is_mapped(self):
        codes = {meta["code"] for _, meta in self.errors()}
        self.assertEqual(codes, set(EXPECTED))
        self.assertEqual(codes, set(social_api.ERROR_CODES))

    def test_every_contract_error_example(self):
        for name, meta in self.errors():
            example = contract_example(name)
            with self.subTest(name):
                rec = Recorder(lambda request, example=example, meta=meta: json_response(
                    example, meta["status"], request, Retry_After="7") if meta["status"] in (429, 503)
                    else json_response(example, meta["status"], request))
                with self.assertRaises(IntegrationError) as caught:
                    rec.client().post("/v1/ai/generate", {"task": "sentiment"}, capability="ai")
                error = caught.exception
                self.assertIs(type(error), EXPECTED[meta["code"]])
                self.assertEqual(error.code, meta["code"])
                self.assertEqual(error.status_code, meta["status"])
                self.assertEqual(error.reason, example["error"]["reason"])
                self.assertEqual(error.capability, "ai")
                self.assertEqual(error.detail, example["error"]["message"])
                self.assertEqual(error.request_id, rec.requests[0].headers["X-Request-ID"])
                # The service's text stays out of the message; Sentinel's neutral text names the code and request.
                self.assertNotIn(example["error"]["message"], str(error))
                self.assertIn(meta["code"], str(error))
                self.assertIn(error.request_id, str(error))
                self.assertTrue(str(error).startswith("BeeSoft Social API"))
                # An answer carrying the envelope is not retried, unless it is one of the service's short refusals.
                if (meta["code"], example["error"]["reason"]) in social_api.SHORT_REFUSALS:
                    self.assertEqual(len(rec.requests), 3)
                    self.assertEqual(rec.sleeps, [7.0, 10.0])
                else:
                    self.assertEqual(len(rec.requests), 1)
                    self.assertEqual(rec.sleeps, [])
                if isinstance(error, RateLimitError):
                    self.assertEqual(error.retry_after, 7)

    def test_retry_after_from_the_envelope_when_there_is_no_header(self):
        rec = Recorder(lambda request: json_response(contract_example("error-rate_limited.json"), 429, request))
        with self.assertRaises(RateLimitError) as caught:
            rec.client().post("/v1/news/latest", {}, capability="news")
        self.assertEqual(caught.exception.retry_after, 12)

    def test_mapping_by_status_without_an_envelope(self):
        cases = [
            (400, APIResponseError), (401, ServiceAuthError), (403, ServiceAuthError), (404, APIResponseError),
            (413, APIResponseError), (429, RateLimitError), (500, APIResponseError),
        ]
        for status, expected in cases:
            with self.subTest(status):
                rec = Recorder(edge_page(status))
                with self.assertRaises(IntegrationError) as caught:
                    rec.client().post("/v1/news/latest", {}, capability="news")
                self.assertIs(type(caught.exception), expected)
                self.assertEqual(caught.exception.status_code, status)
                self.assertNotIn("Bad Gateway", str(caught.exception))
                self.assertEqual(len(rec.requests), 1)
        rec = Recorder(edge_page(429))
        with self.assertRaises(RateLimitError) as caught:
            rec.client().post("/v1/news/latest", {}, capability="news")
        self.assertEqual(caught.exception.retry_after, social_api.DEFAULT_RETRY_AFTER)

    def test_an_unknown_code_falls_back_to_the_status(self):
        body = {"error": {"code": "something_new", "message": "x", "request_id": "r"}}
        rec = Recorder(lambda request: json_response(body, 403, request))
        with self.assertRaises(ServiceAuthError) as caught:
            rec.client().post("/v1/news/latest", {}, capability="news")
        self.assertEqual(caught.exception.code, "unauthorized")
        self.assertNotIn("something_new", str(caught.exception))
        self.assertIn("something_new", caught.exception.detail)

    def test_codes_and_reasons_outside_the_contract_stay_out_of_the_message(self):
        # Both look like codes (lower case and underscores) but neither is in the contract's enums.
        cases = [
            ({"code": "upstream_error", "reason": "acme_quota_exceeded"}, 502, APIResponseError, "upstream_error"),
            ({"code": "acme_bad_key", "reason": "acme_quota"}, 400, APIResponseError, "bad_response"),
            ({"code": "acme_quota", "reason": "daily_quota"}, 429, RateLimitError, "rate_limited"),
        ]
        for envelope, status, expected, code in cases:
            with self.subTest(envelope):
                body = {"error": {**envelope, "message": "Vendor text", "request_id": "r"}}
                rec = Recorder(lambda request, body=body, status=status: json_response(body, status, request))
                with self.assertLogs("sentinel.integrations.social_api", "WARNING") as logs, \
                        self.assertRaises(IntegrationError) as caught:
                    rec.client().post("/v1/ai/generate", {"task": "sentiment"}, capability="ai")
                error = caught.exception
                self.assertIs(type(error), expected)
                self.assertNotIn("acme", str(error))
                self.assertNotIn("Vendor text", str(error))
                self.assertIn(code, str(error))
                self.assertEqual(error.code, code)
                self.assertNotIn("acme", error.reason or "")
                # The raw values are kept for whoever reads the detail or the log.
                for value in envelope.values():
                    if value.startswith("acme"):
                        self.assertIn(value, error.detail)
                        self.assertIn(value, "\n".join(logs.output))
                self.assertIn("Vendor text", error.detail)
        self.assertEqual(len(rec.requests), 1)

    def test_every_contract_reason_is_known(self):
        for name, meta in self.errors():
            reason = contract_example(name)["error"].get("reason")
            if reason:
                with self.subTest(name):
                    self.assertIn(reason, social_api.KNOWN_REASONS)

    def test_an_unsafe_code_is_not_repeated(self):
        body = {"error": {"code": "Contact SomeVendor <support>", "message": "x", "request_id": "r"}}
        rec = Recorder(lambda request: json_response(body, 400, request))
        with self.assertRaises(APIResponseError) as caught:
            rec.client().post("/v1/news/latest", {}, capability="news")
        self.assertNotIn("SomeVendor", str(caught.exception))
        self.assertEqual(caught.exception.code, "bad_response")

    def test_unreadable_answers(self):
        for answer in (httpx.Response(200, text="not json"), httpx.Response(200, json=[1, 2]),
                       httpx.Response(302, headers={"Location": "https://elsewhere.test/"})):
            with self.subTest(answer.status_code):
                rec = Recorder(answer)
                with self.assertRaises(APIResponseError) as caught:
                    rec.client().post("/v1/news/latest", {}, capability="news")
                self.assertIn("unreadable response", str(caught.exception))
                self.assertEqual(len(rec.requests), 1)

    def test_one_hierarchy(self):
        self.assertIs(IntegrationError, common.exceptions.IntegrationError)
        for error_class in set(EXPECTED.values()) | {ServiceConfigurationError}:
            self.assertTrue(issubclass(error_class, common.exceptions.IntegrationError))
        self.assertFalse(hasattr(common.exceptions, "ProviderNotFoundError"))


class RetryTests(SimpleTestCase):
    def test_a_front_door_502_is_retried(self):
        rec = Recorder(edge_page(502), {"items": []})
        result = rec.client().post("/v1/social/search", {"query": "x"}, capability="social")
        self.assertEqual(result.data, {"items": []})
        self.assertEqual(rec.sleeps, [5.0])
        self.assertEqual(len(rec.requests), 2)
        self.assertEqual(rec.requests[0].headers["X-Request-ID"], rec.requests[1].headers["X-Request-ID"])

    def test_front_door_failures_give_up_after_three_attempts(self):
        for status, expected in ((502, ServiceUnavailableError), (503, ServiceUnavailableError),
                                 (504, ServiceTimeoutError)):
            with self.subTest(status):
                rec = Recorder(edge_page(status))
                with self.assertRaises(expected) as caught:
                    rec.client().post("/v1/news/latest", {}, capability="news")
                self.assertEqual(rec.sleeps, [5.0, 10.0])
                self.assertEqual(len(rec.requests), 3)
                self.assertEqual(caught.exception.status_code, status)
                self.assertIn("front door", str(caught.exception))

    def test_a_connection_error_is_retried(self):
        rec = Recorder(httpx.ConnectError("refused"), {"ok": True})
        result = rec.client().post("/v1/news/latest", {}, capability="news")
        self.assertEqual(result.data, {"ok": True})
        self.assertEqual(rec.sleeps, [5.0])

    def test_a_status_check_is_not_retried(self):
        def busy(request):
            return error_response("upstream_unavailable", 503, request, reason="busy", retry_after=5)

        for answer in (httpx.ConnectError("refused"), edge_page(502), busy):
            with self.subTest(answer):
                rec = Recorder(answer, {"ok": True})
                with self.assertRaises(ServiceUnavailableError):
                    rec.client().status()
                self.assertEqual((len(rec.requests), rec.sleeps), (1, []))

    def test_the_service_unreachable(self):
        rec = Recorder(httpx.ConnectTimeout("no route"))
        with self.assertRaises(ServiceUnavailableError) as caught:
            rec.client().post("/v1/news/latest", {}, capability="news")
        self.assertEqual(len(rec.requests), 3)
        self.assertEqual(rec.sleeps, [5.0, 10.0])
        self.assertEqual(caught.exception.code, "unreachable")
        self.assertIn("unreachable", str(caught.exception))

    def test_a_read_timeout_is_not_retried(self):
        rec = Recorder(httpx.ReadTimeout("slow"))
        with self.assertRaises(ServiceTimeoutError) as caught:
            rec.client().post("/v1/ai/generate", {}, capability="ai")
        self.assertEqual(len(rec.requests), 1)
        self.assertEqual(rec.sleeps, [])
        self.assertIn("within 330 s", str(caught.exception))

    def test_a_service_answer_with_an_envelope_is_not_retried(self):
        rec = Recorder(lambda request: json_response(contract_example("error-upstream_unavailable.json"), 503,
                                                     request))
        with self.assertRaises(ServiceUnavailableError):
            rec.client().post("/v1/social/search", {}, capability="social")
        self.assertEqual(len(rec.requests), 1)
        self.assertEqual(rec.sleeps, [])

    def test_the_services_short_refusals_are_retried(self):
        # Every AI slot taken (busy), or this client over its rate (client_quota): the service refused before calling
        # any upstream and asks to come back shortly, so the call waits max(Retry-After, the delay) and is sent again.
        for code, status, reason, retry_after in (("upstream_unavailable", 503, "busy", 5),
                                                  ("rate_limited", 429, "client_quota", 6)):
            with self.subTest(reason):
                rec = Recorder(lambda request, c=code, s=status, r=reason, a=retry_after: error_response(
                    c, s, request, reason=r, retry_after=a), {"ok": True})
                with self.assertLogs("sentinel.integrations.social_api", "WARNING") as logs:
                    result = rec.client().post("/v1/ai/generate", {"task": "sentiment"}, capability="ai")
                self.assertEqual(result.data, {"ok": True})
                self.assertEqual(rec.sleeps, [float(max(retry_after, 5))])
                self.assertEqual(len(rec.requests), 2)
                self.assertEqual(rec.requests[0].headers["X-Request-ID"], rec.requests[1].headers["X-Request-ID"])
                self.assertEqual(rec.requests[0].content, rec.requests[1].content)
                self.assertIn(f"{code}/{reason}", "\n".join(logs.output))

    def test_short_refusals_give_up_after_three_attempts(self):
        # The wait is the larger of the service's Retry-After (header first, then the envelope) and the usual delay.
        cases = [
            ("upstream_unavailable", 503, "busy", 5, {}, ServiceUnavailableError, [5.0, 10.0]),
            ("rate_limited", 429, "client_quota", 12, {}, RateLimitError, [12.0, 12.0]),
            ("rate_limited", 429, "client_quota", None, {"Retry-After": "3"}, RateLimitError, [5.0, 10.0]),
            ("rate_limited", 429, "client_quota", 2, {"Retry-After": "30"}, RateLimitError, [30.0, 30.0]),
            ("upstream_unavailable", 503, "busy", 0, {}, ServiceUnavailableError, [5.0, 10.0]),
        ]
        for code, status, reason, retry_after, headers, expected, sleeps in cases:
            with self.subTest(reason=reason, retry_after=retry_after, headers=headers):
                def refuse(request, c=code, s=status, r=reason, a=retry_after, h=headers):
                    answer = error_response(c, s, request, reason=r, retry_after=a)
                    answer.headers.update(h)
                    return answer
                rec = Recorder(refuse)
                with self.assertRaises(expected) as caught:
                    rec.client().post("/v1/ai/generate", {"task": "sentiment"}, capability="ai")
                self.assertEqual(rec.sleeps, sleeps)
                self.assertEqual(len(rec.requests), 3)
                self.assertEqual((caught.exception.code, caught.exception.reason), (code, reason))

    def test_other_refusals_and_long_waits_are_not_retried(self):
        cases = [
            ("rate_limited", 429, "daily_quota", 5),  # today's quota: never, however short the wait
            ("upstream_rate_limited", 429, "quota_exhausted", 5),  # the provider's own limit
            ("upstream_rate_limited", 429, "client_quota", 5),  # a known reason under another code
            ("upstream_unavailable", 503, "unreachable", 5),
            ("upstream_unavailable", 503, "not_configured", 5),
            ("rate_limited", 429, None, 5),
            ("upstream_unavailable", 503, "busy", 31),  # longer than MAX_REFUSAL_WAIT
            ("rate_limited", 429, "client_quota", 120),
            ("upstream_unavailable", 503, "busy", None),  # no Retry-After at all
        ]
        for code, status, reason, retry_after in cases:
            with self.subTest(code=code, reason=reason, retry_after=retry_after):
                rec = Recorder(lambda request, c=code, s=status, r=reason, a=retry_after: error_response(
                    c, s, request, reason=r, retry_after=a), {"ok": True})
                with self.assertRaises(IntegrationError):
                    rec.client().post("/v1/ai/generate", {"task": "sentiment"}, capability="ai")
                self.assertEqual((len(rec.requests), rec.sleeps), (1, []))
        # An unhashable reason is not one of them either.
        body = {"error": {"code": "rate_limited", "reason": ["client_quota"], "retry_after": 5, "message": "x"}}
        rec = Recorder(lambda request: json_response(body, 429, request), {"ok": True})
        with self.assertRaises(RateLimitError):
            rec.client().post("/v1/ai/generate", {"task": "sentiment"}, capability="ai")
        self.assertEqual((len(rec.requests), rec.sleeps), (1, []))

    def test_a_front_door_500_is_not_retried(self):
        rec = Recorder(edge_page(500))
        with self.assertRaises(APIResponseError):
            rec.client().post("/v1/social/search", {}, capability="social")
        self.assertEqual(len(rec.requests), 1)


class SecrecyTests(SimpleTestCase):
    def test_the_key_and_the_body_never_reach_logs_or_messages(self):
        secret_term = "private-search-term-4711"
        rec = Recorder(edge_page(502), edge_page(502), lambda request: json_response(
            contract_example("error-upstream_error.json"), 502, request), {"ok": True})
        client = rec.client()
        with self.assertLogs("sentinel.integrations.social_api", "DEBUG") as logs:
            with self.assertRaises(APIResponseError) as caught:
                client.post("/v1/social/search", {"query": secret_term}, capability="social")
            client.post("/v1/social/search", {"query": secret_term}, capability="social")
        text = "\n".join(logs.output)
        for leaked in (KEY, secret_term):
            self.assertNotIn(leaked, text)
            self.assertNotIn(leaked, str(caught.exception))
            self.assertNotIn(leaked, repr(caught.exception.args))
        self.assertNotIn(KEY, repr(client))
        self.assertNotIn(KEY, repr(client.settings))
        # The service's own explanation is logged (it is neutral by contract), not put in the message.
        self.assertIn("not valid JSON", text)
        self.assertNotIn("not valid JSON", str(caught.exception))


class SettingsTests(SimpleTestCase):
    def tearDown(self):
        reset_client()

    @override_settings(BEESOFT_SOCIAL_API_URL="", BEESOFT_SOCIAL_API_KEY="")
    def test_unconfigured(self):
        with self.assertRaises(ServiceConfigurationError) as caught:
            get_client()
        self.assertIn("BEESOFT_SOCIAL_API_URL", str(caught.exception))

    def test_url_and_key_are_both_needed_and_the_url_must_be_http(self):
        for url, key in (("https://social-api.test", ""), ("", KEY), ("ftp://social-api.test", KEY),
                         ("social-api.test", KEY)):
            with self.subTest(url=url), override_settings(BEESOFT_SOCIAL_API_URL=url, BEESOFT_SOCIAL_API_KEY=key):
                with self.assertRaises(ServiceConfigurationError):
                    ClientSettings.from_django()

    @override_settings(**CONFIGURED)
    def test_defaults(self):
        with mock.patch.dict(os.environ, {"SENTINEL_VERSION": ""}):
            cfg = ClientSettings.from_django()
        self.assertEqual((cfg.base_url, cfg.timeout, cfg.ai_timeout, cfg.scraping_timeout, cfg.version),
                         ("https://social-api.test", 75, 330, 210, "dev"))

    @override_settings(BEESOFT_SOCIAL_API_URL="https://social-api.test/", BEESOFT_SOCIAL_API_KEY=KEY,
                       BEESOFT_SOCIAL_API_TIMEOUT=20, BEESOFT_SOCIAL_API_AI_TIMEOUT="abc",
                       BEESOFT_SOCIAL_API_SCRAPING_TIMEOUT=0)
    def test_settings_and_version(self):
        with mock.patch.dict(os.environ, {"SENTINEL_VERSION": "2026.12.1-abc123"}):
            cfg = ClientSettings.from_django()
        self.assertEqual((cfg.base_url, cfg.timeout, cfg.ai_timeout, cfg.scraping_timeout, cfg.version),
                         ("https://social-api.test", 20, 330, 210, "2026.12.1-abc123"))
        with mock.patch.dict(os.environ, {"SENTINEL_VERSION": "bad version\r\n"}):
            self.assertEqual(ClientSettings.from_django().version, "dev")

    @override_settings(**CONFIGURED)
    def test_one_client_per_process_rebuilt_when_settings_change(self):
        first = get_client()
        self.assertIs(get_client(), first)
        with override_settings(BEESOFT_SOCIAL_API_TIMEOUT=10):
            second = get_client()
        self.assertIsNot(second, first)
        self.assertEqual(second.settings.timeout, 10)
        with mock.patch.object(SocialApiClient, "close") as close:
            reset_client()
        close.assert_called_once()
        self.assertIsNot(get_client(), second)

    def test_test_settings_are_not_a_real_address(self):
        self.assertTrue(re.fullmatch(r"https://[a-z-]+\.test", TEST_SETTINGS.base_url))

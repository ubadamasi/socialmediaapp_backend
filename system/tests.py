"""System status of the BeeSoft Social API, the one external service (GET /v1/status through a fake transport)."""
from unittest import mock

from django.test import SimpleTestCase

from integrations.testing import (
    contract_example, error_response, fake_social_api, front_door_page, json_response, refuse_connection,
)
from system.services import ServiceHealthService


def check(handler):
    requests = []

    def recording(request):
        requests.append(request)
        return handler(request)

    with mock.patch("integrations.client.get_client", return_value=fake_social_api(recording)):
        return ServiceHealthService.check_beesoft_social_api(), requests


def status_with(**capabilities):
    status = contract_example("status.response.json")
    for name, changes in capabilities.items():
        status["capabilities"][name].update(changes)
    return status


class BeeSoftSocialApiStatusTests(SimpleTestCase):
    def test_unconfigured_without_url_or_key(self):
        # manage.py test forces both settings empty, so no test can reach a real service.
        result = ServiceHealthService.check_beesoft_social_api()
        self.assertEqual(result["status"], "unconfigured")
        self.assertIn("BEESOFT_SOCIAL_API_URL", result["message"])

    def test_healthy_with_the_capability_summary_and_version(self):
        result, requests = check(lambda request: status_with())
        self.assertEqual(result["status"], "healthy")
        self.assertEqual(result["message"], "ai ok; news ok; scraping disabled; social ok; version 1.0.0")
        self.assertIsInstance(result["latency_ms"], float)
        self.assertEqual([(r.method, r.url.path) for r in requests], [("GET", "/v1/status")])

    def test_unknown_after_a_restart_is_healthy(self):
        result, _ = check(lambda request: status_with(news={"status": "unknown"}))
        self.assertEqual(result["status"], "healthy")

    def test_degraded_when_a_capability_fails(self):
        result, _ = check(lambda request: status_with(ai={"status": "degraded"}))
        self.assertEqual(result["status"], "degraded")
        self.assertIn("ai degraded", result["message"])

    def test_a_capability_not_enabled_is_named_but_not_counted(self):
        # The reconciled contract: only capabilities enabled for this deployment count towards the status.
        result, _ = check(lambda request: status_with(news={"enabled_for_client": False, "status": "degraded"},
                                                      social={"enabled_for_client": True, "status": "disabled"}))
        self.assertEqual(result["status"], "healthy")
        self.assertIn("news not enabled", result["message"])
        self.assertIn("social disabled", result["message"])

    def test_scraping_enabled_and_failing_is_degraded(self):
        result, _ = check(lambda request: status_with(
            scraping={"configured": True, "enabled_for_client": True, "status": "degraded"}))
        self.assertEqual(result["status"], "degraded")

    def test_unavailable_when_unreachable(self):
        result, requests = check(refuse_connection)
        self.assertEqual(result["status"], "unavailable")
        self.assertIn("BeeSoft Social API", result["error"])
        self.assertEqual(len(requests), 1)  # a status check is never retried

    def test_unavailable_when_the_front_door_answers(self):
        result, _ = check(lambda request: front_door_page(502))
        self.assertEqual(result["status"], "unavailable")

    def test_unhealthy_when_the_key_is_refused(self):
        result, _ = check(lambda request: error_response("unauthorized", 401, request,
                                                         message="UpstreamCo says no"))
        self.assertEqual(result["status"], "unhealthy")
        self.assertIn("client key", result["error"])
        self.assertNotIn("UpstreamCo", result["error"])

    def test_all_services_have_one_external_entry(self):
        with mock.patch("integrations.client.get_client",
                        return_value=fake_social_api(lambda request: json_response(status_with(), 200, request))):
            status = ServiceHealthService.get_all_service_status()
        self.assertEqual(sorted(status["services"]), ["beesoft_social_api", "cache", "database", "task_queue"])
        self.assertEqual(status["services"]["beesoft_social_api"]["status"], "healthy")

"""Malformed query and path parameters are the client's mistake: HTTP 400 naming the parameter, never HTTP 500. The
DAST API scan of 22 November 2026 (C-03) found these endpoints answering 500 to such values."""
import uuid
from datetime import date

from django.core.exceptions import ValidationError as DjangoValidationError
from django.test import SimpleTestCase
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework.test import APIClient

from common.api_errors import api_exception_handler
from common.params import date_param, datetime_param, int_param, uuid_param
from common.testing import ThrottleFreeTestCase
from users.models import AdminUser, Role, UserRole


class HelperTests(SimpleTestCase):
    def test_uuid(self):
        value = uuid.uuid4()
        self.assertEqual(uuid_param({"id": str(value)}, "id"), value)
        self.assertIsNone(uuid_param({}, "id"))
        self.assertIsNone(uuid_param({"id": ""}, "id"))
        with self.assertRaises(ValidationError) as caught:
            uuid_param({"id": "session_id"}, "id")
        self.assertIn("id", caught.exception.detail)

    def test_int_within_bounds(self):
        self.assertEqual(int_param({}, "days", 7, 1, 90), 7)
        self.assertEqual(int_param({"days": "30"}, "days", 7, 1, 90), 30)
        self.assertEqual(int_param({"days": "500"}, "days", 7, 1, 90), 90)
        self.assertEqual(int_param({"days": "-3"}, "days", 7, 1, 90), 1)
        for bad in ("x", "1.5", "S4feV4lu3", "'"):
            with self.assertRaises(ValidationError):
                int_param({"days": bad}, "days", 7, 1, 90)

    def test_dates(self):
        self.assertEqual(date_param({"d": "2026-11-22"}, "d"), date(2026, 11, 22))
        midnight = datetime_param({"d": "2026-11-01"}, "d")
        self.assertTrue(timezone.is_aware(midnight))
        self.assertEqual((midnight.hour, midnight.minute), (0, 0))
        self.assertEqual(datetime_param({"d": "2026-11-01T10:00:00Z"}, "d").hour, 10)
        for bad in ("yesterday", "date_from", "2026-02-31", "2026-13-01"):
            with self.assertRaises(ValidationError):
                datetime_param({"d": bad}, "d")
            with self.assertRaises(ValidationError):
                date_param({"d": bad}, "d")

    def test_orm_validation_error_is_answered_with_400(self):
        response = api_exception_handler(DjangoValidationError("“abc” is not a valid UUID."), {})
        self.assertEqual(response.status_code, 400)


class EndpointTests(ThrottleFreeTestCase):
    MALFORMED = [
        "/api/v1/posts/?session_id=session_id",
        "/api/v1/posts/?signal_id=signal_id",
        "/api/v1/posts/?date_from=date_from",
        "/api/v1/posts/by-session/session_id/",
        "/api/v1/posts/by-signal/signal_id/",
        "/api/v1/posts/top_engaged/?days=x",
        "/api/v1/news/?date_to=yesterday",
        "/api/v1/news/?session_id=abc",
        "/api/v1/news/by-session/session_id/",
        "/api/v1/signals/?session_id=abc",
        "/api/v1/alerts/?signal=signal",
        "/api/v1/alerts/?listening_session=x",
        "/api/v1/alerts/?bucket_date=bucket_date",
        "/api/v1/dashboard/reports/?session_id=session_id",
        "/api/v1/dashboard/reports/recent/?limit=many",
        "/api/v1/dashboard/trending/?days=S4feV4lu3",
        "/api/v1/dashboard/sentiment-trends/?days=%27",
        "/api/v1/dashboard/analytics/keywords/?limit=ZAP",
        "/api/v1/dashboard/analytics/platforms/?days=ZAP",
        "/api/v1/dashboard/analytics/engagement/?days=ZAP",
        "/api/v1/dashboard/analytics/authors/?days=ZAP",
        "/api/v1/dashboard/analytics/timeline/?days=ZAP",
    ]

    def setUp(self):
        super().setUp()
        admin = AdminUser.objects.create_user(email="admin@example.org", password="Correct-Horse-Battery-9",
                                              is_staff=True)
        UserRole.objects.create(user=admin, role=Role.objects.get(code="administrator"), is_primary=True)
        self.client = APIClient()
        self.client.force_authenticate(admin)

    def test_malformed_values_are_answered_with_400(self):
        for url in self.MALFORMED:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 400, response.content[:200])

    def test_nul_characters_are_refused(self):
        for url in ("/api/v1/sessions/?status=%00", "/api/v1/posts/?search=a%00b", "/api/v1/signals/?%00=x"):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 400)
                self.assertIn("NUL", response.json()["detail"])
        self.assertEqual(self.client.get("/api/v1/sessions/?status=running").status_code, 200)

    def test_well_formed_values_still_work(self):
        for url in [f"/api/v1/posts/?session_id={uuid.uuid4()}", "/api/v1/posts/?date_from=2026-11-01",
                    "/api/v1/posts/?date_from=2026-11-01T10:00:00Z&date_to=2026-11-30",
                    f"/api/v1/posts/by-session/{uuid.uuid4()}/", f"/api/v1/news/?session_id={uuid.uuid4()}",
                    f"/api/v1/alerts/?signal={uuid.uuid4()}&bucket_date=2026-11-22",
                    "/api/v1/dashboard/trending/?days=7", "/api/v1/dashboard/analytics/timeline/?days=500",
                    "/api/v1/posts/top_engaged/?days=3&limit=5"]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

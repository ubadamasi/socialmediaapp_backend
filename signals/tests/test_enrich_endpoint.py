"""POST /api/v1/signals/{id}/enrich/ is refused while author profiling is switched off (ENRICHMENT_ENABLED)."""
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from signals.models import Signal
from users.models import AdminUser, Role, UserRole


class EnrichEndpointTests(TestCase):
    def setUp(self):
        self.user = AdminUser.objects.create_user(email="analyst@example.org", password="Correct-Horse-Battery-9",
                                                  is_staff=True)
        UserRole.objects.create(user=self.user, role=Role.objects.get(code="analyst"), is_primary=True)
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        self.signal = Signal.objects.create(keyword="fuel")

    @override_settings(ENRICHMENT_ENABLED=False)
    def test_refused_when_off(self):
        response = self.client.post(f"/api/v1/signals/{self.signal.id}/enrich/", {}, format="json")
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "enrichment_disabled")

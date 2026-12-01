from datetime import timedelta
from unittest import mock

from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from audit.models import AuditEvent
from audit.services import client_ip, record, retention_days
from audit.tasks import purge_expired_events
from users.models import AdminUser, Role, UserRole
from common.testing import ThrottleFreeTestCase


def make_user(email, role_code=None, **extra):
    user = AdminUser.objects.create_user(email=email, password="Correct-Horse-9", is_staff=True, **extra)
    if role_code:
        UserRole.objects.create(user=user, role=Role.objects.get(code=role_code), is_primary=True)
    return user


class AuditMiddlewareTests(ThrottleFreeTestCase):
    def setUp(self):
        super().setUp()
        self.client = APIClient()
        self.operator = make_user("operator@example.org", "operator")
        self.client.force_authenticate(self.operator)

    def test_write_request_is_recorded_with_actor_outcome_and_target(self):
        response = self.client.post("/api/v1/signals/00000000-0000-0000-0000-000000000000/archive/")
        event = AuditEvent.objects.get()
        self.assertEqual(event.action, "signals.archive")
        self.assertEqual(event.actor, self.operator)
        self.assertEqual(event.actor_email, "operator@example.org")
        self.assertEqual(event.status_code, response.status_code)
        self.assertEqual(event.target_id, "00000000-0000-0000-0000-000000000000")
        self.assertEqual(event.method, "POST")

    def test_plain_reads_are_not_recorded(self):
        self.client.get("/api/v1/signals/")
        self.assertFalse(AuditEvent.objects.exists())

    def test_denied_request_is_recorded_as_denied(self):
        viewer = make_user("viewer@example.org", "viewer")
        self.client.force_authenticate(viewer)
        self.client.post("/api/v1/flows/initiate/", {"name": "x", "flow_type": "directed", "keywords": ["a"]},
                         format="json")
        event = AuditEvent.objects.get()
        self.assertEqual(event.action, "flows.initiate")
        self.assertEqual(event.outcome, AuditEvent.Outcome.DENIED)

    def test_auth_endpoints_are_left_to_their_own_events(self):
        APIClient().post("/api/v1/auth/token/", {"email": "nobody@example.org", "password": "x"}, format="json")
        self.assertFalse(AuditEvent.objects.exclude(action__startswith="auth.").exists())


class AuditModelTests(TestCase):
    def test_events_are_append_only(self):
        event = record("test.event", outcome=AuditEvent.Outcome.SUCCESS)
        event.action = "changed"
        with self.assertRaises(PermissionError):
            event.save()
        with self.assertRaises(PermissionError):
            event.delete()

    def test_record_never_raises(self):
        with mock.patch.object(AuditEvent, "save", side_effect=RuntimeError("db down")):
            self.assertIsNone(record("test.event", outcome=AuditEvent.Outcome.SUCCESS))

    @override_settings(AUDIT_RETENTION_DAYS=30)
    def test_retention_never_below_twelve_months(self):
        self.assertEqual(retention_days(), 366)

    def test_purge_removes_only_expired_events(self):
        old = record("old.event", outcome=AuditEvent.Outcome.SUCCESS)
        recent = record("recent.event", outcome=AuditEvent.Outcome.SUCCESS)
        AuditEvent.objects.filter(pk=old.pk).update(occurred_at=timezone.now() - timedelta(days=retention_days() + 1))
        self.assertEqual(purge_expired_events(), 1)
        self.assertEqual(list(AuditEvent.objects.values_list("pk", flat=True)), [recent.pk])


class ClientIpTests(TestCase):
    def _request(self, remote, forwarded=None):
        meta = {"REMOTE_ADDR": remote}
        if forwarded:
            meta["HTTP_X_FORWARDED_FOR"] = forwarded
        return mock.Mock(META=meta)

    @override_settings(REST_FRAMEWORK={"NUM_PROXIES": 2})
    def test_client_is_the_address_the_edge_saw(self):
        from rest_framework.settings import api_settings
        api_settings.reload()
        try:
            self.assertEqual(client_ip(self._request("172.18.0.5", "41.58.1.2, 172.19.0.3")), "41.58.1.2")
            self.assertEqual(client_ip(self._request("172.18.0.5", "garbage, 172.19.0.3")), None)
        finally:
            api_settings.reload()

    def test_without_proxies_it_is_the_peer(self):
        self.assertEqual(client_ip(self._request("10.0.0.7", "1.2.3.4")), "10.0.0.7")


class AuditApiTests(TestCase):
    def setUp(self):
        self.admin = make_user("admin@example.org", "administrator")
        self.analyst = make_user("analyst@example.org", "analyst")
        record("flows.initiate", outcome=AuditEvent.Outcome.SUCCESS, actor=self.admin)
        record("auth.login", outcome=AuditEvent.Outcome.FAILURE, actor_email="=cmd|calc")

    def test_only_administrators_can_read_the_trail(self):
        client = APIClient()
        client.force_authenticate(self.analyst)
        self.assertEqual(client.get("/api/v1/audit/events/").status_code, 403)
        client.force_authenticate(self.admin)
        response = client.get("/api/v1/audit/events/?outcome=failure")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([e["action"] for e in response.data["results"]], ["auth.login"])

    def test_export_is_csv_safe_and_itself_recorded(self):
        client = APIClient()
        client.force_authenticate(self.admin)
        response = client.get("/api/v1/audit/events/export/?action=auth")
        body = b"".join(response.streaming_content).decode()
        self.assertIn("'=cmd|calc", body)
        self.assertTrue(AuditEvent.objects.filter(action="audit-events.export", actor=self.admin).exists())


class GuardMigrationTests(TestCase):
    def test_trigger_sql_is_sent_without_placeholder_parsing(self):
        """The guard's RAISE message contains "%": sent with params, psycopg would read it as a placeholder and fail."""
        import importlib
        from unittest import mock

        migration = importlib.import_module("audit.migrations.0002_append_only_guard")
        editor = mock.Mock()
        editor.connection.vendor = "postgresql"
        migration.create_guard(None, editor)
        migration.drop_guard(None, editor)
        for call in editor.execute.call_args_list:
            self.assertIsNone(call.kwargs.get("params", "missing"))

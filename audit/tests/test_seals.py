"""Tamper evidence: the audit trail's hash chain detects events changed, removed or inserted after sealing."""
from datetime import timedelta
from io import StringIO
from unittest import mock

from django.core.management import CommandError, call_command
from django.test import TestCase
from django.utils import timezone

from audit import seals
from audit.models import AuditEvent, AuditSeal


def event(minutes_ago, action="flows.initiate", **extra):
    return AuditEvent.objects.create(
        occurred_at=timezone.now() - timedelta(minutes=minutes_ago), actor_email="analyst@example.org",
        action=action, outcome="success", method="POST", path="/api/v1/flows/initiate/", status_code=201,
        ip_address="10.0.0.1", details={"keywords": ["fuel"]}, **extra)


class SealTests(TestCase):
    def setUp(self):
        self.events = [event(30 - n) for n in range(5)]

    def test_seal_and_verify(self):
        first = seals.seal_events()
        self.assertEqual(first.events, 5)
        self.assertEqual(first.previous_hash, seals.GENESIS)
        later = event(10, action="reports.generate")
        second = seals.seal_events()
        self.assertEqual((second.events, second.previous_hash, second.last_event_id), (1, first.hash, later.id))
        self.assertIsNone(seals.seal_events())
        report = seals.verify_chain()
        self.assertTrue(report["ok"], report)
        self.assertEqual((report["verified"], report["events_verified"], report["unsealed"]), (2, 6, 0))

    def test_recent_events_wait_for_the_next_run(self):
        event(0)
        seals.seal_events()
        self.assertEqual(seals.verify_chain()["unsealed"], 1)

    def test_a_changed_event_breaks_its_seal(self):
        seals.seal_events()
        # A database-level change (the application refuses it; on PostgreSQL the trigger does too)
        AuditEvent.objects.filter(id=self.events[2].id).update(action="flows.cancel")
        report = seals.verify_chain()
        self.assertFalse(report["ok"])
        self.assertIn("changed, removed or inserted", report["problems"][0])

    def test_a_removed_recent_event_breaks_its_seal(self):
        seals.seal_events()
        AuditEvent.objects.filter(id=self.events[0].id)._raw_delete(AuditEvent.objects.db)
        self.assertFalse(seals.verify_chain()["ok"])

    def test_an_event_slipped_into_a_sealed_range_breaks_it(self):
        seals.seal_events()
        event(28, action="users.delete")   # back-dated into the sealed range
        self.assertFalse(seals.verify_chain()["ok"])

    def test_a_changed_seal_breaks_the_chain(self):
        seals.seal_events()
        event(10)
        seals.seal_events()
        AuditSeal.objects.filter(id=AuditSeal.objects.order_by("id").first().id).update(events=4)
        report = seals.verify_chain()
        self.assertFalse(report["ok"])
        self.assertIn("chain link broken", report["problems"][0])

    def test_deleting_a_user_does_not_break_the_chain(self):
        from users.models import AdminUser
        user = AdminUser.objects.create_user(email="leaver@example.org", password="Correct-Horse-Battery-9")
        event(8, actor=user)
        seals.seal_events()
        user.delete()   # the events keep actor_email; actor becomes NULL
        self.assertTrue(seals.verify_chain()["ok"])

    def test_events_purged_by_retention_are_not_tampering(self):
        old = [event(60 * 24 * 500 + n) for n in range(3)]
        seals.seal_events()
        AuditEvent.objects.filter(id__in=[e.id for e in old])._raw_delete(AuditEvent.objects.db)
        report = seals.verify_chain()
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["purged"], 1)

    def test_seals_are_append_only(self):
        seal = seals.seal_events()
        with self.assertRaises(PermissionError):
            seal.save()
        with self.assertRaises(PermissionError):
            seal.delete()


class VerifyCommandTests(TestCase):
    def test_command_reports_and_fails_on_a_broken_chain(self):
        target = event(20)
        out = StringIO()
        call_command("verify_audit_chain", seal=True, stdout=out)
        self.assertIn("Audit chain intact", out.getvalue())
        self.assertIn("Latest seal hash", out.getvalue())
        AuditEvent.objects.filter(id=target.id).update(outcome="failure")
        with self.assertRaises(CommandError):
            call_command("verify_audit_chain", stdout=StringIO())

    def test_scheduled_task_seals_everything_pending(self):
        from audit.tasks import seal_pending_events
        for n in range(3):
            event(20 + n)
        with mock.patch.object(seals, "BATCH", 2):
            self.assertEqual(seal_pending_events(), 3)
        self.assertEqual(list(AuditSeal.objects.order_by("id").values_list("events", flat=True)), [2, 1])
        self.assertTrue(seals.verify_chain()["ok"])

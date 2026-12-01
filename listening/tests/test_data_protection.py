from datetime import timedelta

from django.test import TestCase, override_settings
from django.utils import timezone

from alerts.models import Alert
from audit.models import AuditEvent
from enrichment.models import EnrichmentResult
from listening.models import AuthorSuppression, ListeningSession, SocialPost
from listening.retention import erase_author, purge_expired_collections
from reporting.models import Report


def make_post(session, handle, platform="twitter", n=0):
    return SocialPost.objects.create(post_id=f"https://x.test/{handle}/{n}", platform=platform, content="hello",
                                     author_username=handle, listening_session=session,
                                     published_at=timezone.now())


def age(model, obj, days):
    model.objects.filter(pk=obj.pk).update(created_at=timezone.now() - timedelta(days=days))


class RetentionTests(TestCase):
    def test_nothing_is_deleted_until_a_period_is_set(self):
        session = ListeningSession.objects.create(name="old", status="completed")
        age(ListeningSession, session, 999)
        self.assertIsNone(purge_expired_collections())
        self.assertTrue(ListeningSession.objects.filter(pk=session.pk).exists())

    @override_settings(DATA_RETENTION_DAYS=90)
    def test_old_collections_reports_and_alerts_go_recent_and_running_ones_stay(self):
        old = ListeningSession.objects.create(name="old", status="completed")
        running = ListeningSession.objects.create(name="running", status="running")
        recent = ListeningSession.objects.create(name="recent", status="completed")
        make_post(old, "a")
        make_post(recent, "b")
        old_report = Report.objects.create(name="r", template="trend_report", format="json")
        old_alert = Alert.objects.create(flag_type="incitement", bucket_date=timezone.now().date(), severity=50)
        for model, obj in ((ListeningSession, old), (ListeningSession, running), (Report, old_report),
                           (Alert, old_alert)):
            age(model, obj, 120)

        counts = purge_expired_collections()

        self.assertEqual(counts, {"sessions": 1, "social_posts": 1, "reports": 1, "alerts": 1})
        self.assertEqual(set(ListeningSession.objects.values_list("name", flat=True)), {"running", "recent"})
        self.assertEqual(list(SocialPost.objects.values_list("author_username", flat=True)), ["b"])
        self.assertTrue(AuditEvent.objects.filter(action="data.retention_purge").exists())


class ErasureTests(TestCase):
    def test_author_is_erased_and_suppressed(self):
        session = ListeningSession.objects.create(name="s", status="completed")
        make_post(session, "Target", n=1)
        make_post(session, "target", n=2)
        make_post(session, "someone_else", n=3)
        EnrichmentResult.objects.create(listening_session=session, enrichment_type="profile",
                                        target_identifier="target", platform="twitter", profile_data={})
        Report.objects.create(name="r", template="session_summary", format="json",
                              content={"top_authors": [{"author": "target"}]})

        dry = erase_author("twitter", "@Target", dry_run=True)
        self.assertEqual(dry, {"social_posts": 2, "enrichment_results": 1, "reports": 1})
        self.assertEqual(SocialPost.objects.count(), 3)

        erase_author("twitter", "@Target", suppress=True, reason="DSR-1", requested_by="dpo@example.org")
        self.assertEqual(list(SocialPost.objects.values_list("author_username", flat=True)), ["someone_else"])
        self.assertFalse(EnrichmentResult.objects.exists())
        self.assertFalse(Report.objects.exists())
        self.assertIn(("twitter", "target"), AuthorSuppression.suppressed_set())
        event = AuditEvent.objects.get(action="data.erase_author")
        self.assertEqual((event.actor_email, event.target_id), ("dpo@example.org", "twitter:target"))

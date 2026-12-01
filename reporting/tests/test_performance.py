"""The dashboard's heavy aggregates: engagement summed in the database, with the same results as before; caching."""
from datetime import timedelta

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.utils import timezone

from listening.models import ListeningSession, NewsArticle, SocialPost
from reporting.aggregators import DashboardAggregator
from users.models import AdminUser, Role, UserRole


def post(session, n, engagement):
    return SocialPost.objects.create(
        post_id=f"p{n}", platform="twitter", content="text", author_id=f"a{n}", author_username=f"user{n}",
        published_at=timezone.now() - timedelta(hours=1), post_url=f"https://example.org/{n}",
        engagement=engagement, listening_session=session)


class EngagementTests(TestCase):
    def setUp(self):
        cache.clear()
        self.session = ListeningSession.objects.create(name="s", flow_type="directed")

    def test_sums_match_the_rules(self):
        post(self.session, 1, {"likes": 10, "shares": 2, "comments": 3})
        post(self.session, 2, {"likes": 5, "retweets": 7, "replies": 1})           # X fields
        post(self.session, 3, {"likes": 1, "shares": 0, "retweets": 4, "comments": 0, "replies": 2})  # 0 falls back
        post(self.session, 4, {})                                                   # nothing
        post(self.session, 5, {"likes": 2.0})                                       # a float
        data = DashboardAggregator.get_engagement_metrics(days=7)
        self.assertEqual(data["summary"], {"total_posts": 5, "total_likes": 18, "total_shares": 13,
                                           "total_comments": 6, "average_engagement_per_post": 7.4})
        self.assertEqual(len(data["by_day"]), 1)
        self.assertEqual(data["by_day"][0]["total_engagement"], 37)

    def test_no_posts(self):
        data = DashboardAggregator.get_engagement_metrics(days=7)
        self.assertEqual(data["summary"]["total_posts"], 0)
        self.assertEqual(data["by_day"], [])


class CacheTests(TestCase):
    def setUp(self):
        cache.clear()
        self.session = ListeningSession.objects.create(name="s", flow_type="directed")

    @override_settings(DASHBOARD_CACHE_SECONDS=60)
    def test_aggregates_are_kept_for_the_configured_time(self):
        post(self.session, 1, {"likes": 1})
        first = DashboardAggregator.get_engagement_metrics(days=7)
        post(self.session, 2, {"likes": 1})
        self.assertEqual(DashboardAggregator.get_engagement_metrics(days=7), first)          # cached
        self.assertNotEqual(DashboardAggregator.get_engagement_metrics(days=30), first)      # other arguments

    def test_off_by_default_outside_production(self):
        post(self.session, 1, {"likes": 1})
        first = DashboardAggregator.get_engagement_metrics(days=7)
        post(self.session, 2, {"likes": 1})
        self.assertNotEqual(DashboardAggregator.get_engagement_metrics(days=7), first)


class SessionListTests(TestCase):
    def test_query_count_does_not_grow_with_sessions(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext
        from rest_framework.test import APIClient

        admin = AdminUser.objects.create_user(email="admin@example.org", password="Correct-Horse-Battery-9",
                                              is_staff=True)
        UserRole.objects.create(user=admin, role=Role.objects.get(code="administrator"), is_primary=True)
        client = APIClient()
        client.force_authenticate(admin)

        def add_sessions(start, count):
            for s in range(start, start + count):
                session = ListeningSession.objects.create(name=f"s{s}", flow_type="directed")
                for n in range(s % 5):
                    post(session, f"{s}-{n}", {})
                NewsArticle.objects.create(article_id=f"a{s}", title="t", source_name="n",
                                           source_url="https://example.org", published_at=timezone.now(),
                                           listening_session=session)

        def list_sessions():
            with CaptureQueriesContext(connection) as queries:
                response = client.get("/api/v1/sessions/")
            self.assertEqual(response.status_code, 200)
            return response.data.get("results", response.data), len(queries)

        add_sessions(0, 5)
        rows, few = list_sessions()
        self.assertEqual(sorted(r["post_count"] for r in rows), [0, 1, 2, 3, 4])
        self.assertTrue(all(r["article_count"] == 1 for r in rows))
        add_sessions(5, 10)
        rows, many = list_sessions()
        self.assertEqual(len(rows), 15)
        self.assertEqual(few, many)


class TopEngagedTests(TestCase):
    def test_ranks_by_total_engagement(self):
        from rest_framework.test import APIClient
        user = AdminUser.objects.create_user(email="viewer@example.org", password="Correct-Horse-Battery-9")
        UserRole.objects.create(user=user, role=Role.objects.get(code="viewer"), is_primary=True)
        session = ListeningSession.objects.create(name="s", flow_type="directed")
        post(session, 1, {"likes": 5, "retweets": 1})
        post(session, 2, {"likes": 50})
        post(session, 3, {"likes": 1, "replies": 100, "views": 3})
        client = APIClient()
        client.force_authenticate(user)
        response = client.get("/api/v1/posts/top_engaged/?limit=2")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual([p["post_id"] for p in response.data], ["p3", "p2"])

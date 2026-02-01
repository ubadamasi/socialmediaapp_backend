"""Tests for reporting aggregators."""

from django.test import TestCase
from django.utils import timezone

from reporting.aggregators import DashboardAggregator
from listening.models import ListeningSession
from core.enums import FlowType, FlowStatus


class DashboardAggregatorTests(TestCase):
    """Tests for DashboardAggregator."""

    def test_get_system_overview_empty(self):
        """Test system overview with no data."""
        overview = DashboardAggregator.get_system_overview()

        self.assertIn("sessions", overview)
        self.assertIn("content", overview)
        self.assertIn("signals", overview)
        self.assertIn("analysis", overview)
        self.assertIn("flows", overview)

        self.assertEqual(overview["sessions"]["total"], 0)
        self.assertEqual(overview["content"]["total_articles"], 0)
        self.assertEqual(overview["content"]["total_posts"], 0)

    def test_get_system_overview_with_session(self):
        """Test system overview with a session."""
        session = ListeningSession.objects.create(
            name="Test Session",
            flow_type=FlowType.DIRECTED.value,
            status=FlowStatus.PENDING.value,
        )

        overview = DashboardAggregator.get_system_overview()

        self.assertEqual(overview["sessions"]["total"], 1)
        self.assertEqual(overview["sessions"]["active"], 1)

    def test_get_session_summary(self):
        """Test session summary generation."""
        session = ListeningSession.objects.create(
            name="Test Session",
            flow_type=FlowType.DIRECTED.value,
            status=FlowStatus.COMPLETED.value,
            started_at=timezone.now(),
            completed_at=timezone.now(),
        )

        summary = DashboardAggregator.get_session_summary(session)

        self.assertEqual(summary["session"]["name"], "Test Session")
        self.assertEqual(summary["metrics"]["article_count"], 0)
        self.assertEqual(summary["metrics"]["post_count"], 0)
        self.assertIsNone(summary["sentiment"])
        self.assertIsNone(summary["narratives"])

    def test_get_trending_signals_empty(self):
        """Test trending signals with no data."""
        signals = DashboardAggregator.get_trending_signals()
        self.assertEqual(len(signals), 0)

    def test_get_sentiment_trends_empty(self):
        """Test sentiment trends with no data."""
        trends = DashboardAggregator.get_sentiment_trends()
        self.assertEqual(len(trends), 0)

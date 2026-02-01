"""Tests for core enumerations."""
from django.test import TestCase

from core.enums import (
    FlowType,
    FlowStatus,
    SignalStatus,
    SignalSource,
    SentimentType,
    Platform,
    AnalysisType,
    EnrichmentType,
)


class FlowTypeTests(TestCase):
    """Tests for FlowType enum."""

    def test_has_autonomous_type(self):
        """FlowType has AUTONOMOUS value."""
        self.assertEqual(FlowType.AUTONOMOUS.value, "autonomous")

    def test_has_directed_type(self):
        """FlowType has DIRECTED value."""
        self.assertEqual(FlowType.DIRECTED.value, "directed")

    def test_choices_returns_tuples(self):
        """choices() returns list of tuples."""
        choices = FlowType.choices()
        self.assertIsInstance(choices, list)
        self.assertTrue(all(isinstance(c, tuple) and len(c) == 2 for c in choices))


class FlowStatusTests(TestCase):
    """Tests for FlowStatus enum."""

    def test_all_statuses_exist(self):
        """All expected statuses are defined."""
        statuses = [s.value for s in FlowStatus]
        expected = ["pending", "running", "completed", "failed", "cancelled"]
        self.assertEqual(sorted(statuses), sorted(expected))

    def test_is_terminal_property(self):
        """is_terminal returns True for terminal statuses."""
        self.assertTrue(FlowStatus.COMPLETED.is_terminal)
        self.assertTrue(FlowStatus.FAILED.is_terminal)
        self.assertTrue(FlowStatus.CANCELLED.is_terminal)
        self.assertFalse(FlowStatus.PENDING.is_terminal)
        self.assertFalse(FlowStatus.RUNNING.is_terminal)

    def test_is_active_property(self):
        """is_active returns True for active statuses."""
        self.assertTrue(FlowStatus.PENDING.is_active)
        self.assertTrue(FlowStatus.RUNNING.is_active)
        self.assertFalse(FlowStatus.COMPLETED.is_active)
        self.assertFalse(FlowStatus.FAILED.is_active)


class SignalStatusTests(TestCase):
    """Tests for SignalStatus enum."""

    def test_all_statuses_exist(self):
        """All expected statuses are defined."""
        statuses = [s.value for s in SignalStatus]
        expected = ["active", "processed", "archived"]
        self.assertEqual(sorted(statuses), sorted(expected))


class SignalSourceTests(TestCase):
    """Tests for SignalSource enum."""

    def test_all_sources_exist(self):
        """All expected sources are defined."""
        sources = [s.value for s in SignalSource]
        expected = ["manual", "ai_discovered", "news_extracted"]
        self.assertEqual(sorted(sources), sorted(expected))


class SentimentTypeTests(TestCase):
    """Tests for SentimentType enum."""

    def test_all_sentiments_exist(self):
        """All expected sentiment types are defined."""
        sentiments = [s.value for s in SentimentType]
        expected = ["positive", "neutral", "negative"]
        self.assertEqual(sorted(sentiments), sorted(expected))


class PlatformTests(TestCase):
    """Tests for Platform enum."""

    def test_has_twitter(self):
        """Platform has TWITTER value."""
        self.assertEqual(Platform.TWITTER.value, "twitter")

    def test_has_instagram(self):
        """Platform has INSTAGRAM value."""
        self.assertEqual(Platform.INSTAGRAM.value, "instagram")


class AnalysisTypeTests(TestCase):
    """Tests for AnalysisType enum."""

    def test_all_types_exist(self):
        """All expected analysis types are defined."""
        types = [t.value for t in AnalysisType]
        expected = ["signal_discovery", "sentiment", "narrative"]
        self.assertEqual(sorted(types), sorted(expected))


class EnrichmentTypeTests(TestCase):
    """Tests for EnrichmentType enum."""

    def test_all_types_exist(self):
        """All expected enrichment types are defined."""
        types = [t.value for t in EnrichmentType]
        expected = ["profile", "thread"]
        self.assertEqual(sorted(types), sorted(expected))

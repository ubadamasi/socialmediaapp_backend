"""Unit tests for severity computation."""
from django.test import SimpleTestCase

from alerts.severity import compute_severity
from core.enums import FlagSource, FlagType, SeverityBand


class ComputeSeverityTests(SimpleTestCase):
    def test_incitement_high_confidence_lands_in_critical_boundary(self):
        score = compute_severity(
            flag_type=FlagType.INCITEMENT.value,
            source=FlagSource.AI.value,
            ai_confidence=1.0,
        )
        self.assertEqual(score, 80)
        self.assertEqual(SeverityBand.from_score(score), SeverityBand.CRITICAL)

    def test_hate_speech_at_low_confidence_drops_below_medium(self):
        score = compute_severity(
            flag_type=FlagType.HATE_SPEECH.value,
            source=FlagSource.AI.value,
            ai_confidence=0.0,
        )
        # 65 * 0.5 = 32.5 -> int 32; LOW band
        self.assertEqual(score, 32)
        self.assertEqual(SeverityBand.from_score(score), SeverityBand.LOW)

    def test_harassment_at_half_confidence_lands_in_medium(self):
        score = compute_severity(
            flag_type=FlagType.HARASSMENT.value,
            source=FlagSource.AI.value,
            ai_confidence=0.5,
        )
        # 55 * 0.75 = 41.25 -> int 41
        self.assertEqual(score, 41)
        self.assertEqual(SeverityBand.from_score(score), SeverityBand.MEDIUM)

    def test_keyword_match_uses_watchlist_base_no_confidence_multiplier(self):
        score = compute_severity(
            flag_type=FlagType.KEYWORD_MATCH.value,
            source=FlagSource.KEYWORD.value,
            watchlist_base=70,
        )
        self.assertEqual(score, 70)

    def test_keyword_match_engagement_and_co_occurrence_bumps(self):
        score = compute_severity(
            flag_type=FlagType.KEYWORD_MATCH.value,
            source=FlagSource.KEYWORD.value,
            watchlist_base=70,
            post_engagement=500,    # +5 (500 // 100)
            co_occurring_count=2,   # +10 (2 * 5)
        )
        self.assertEqual(score, 85)

    def test_engagement_and_co_occurrence_bumps_are_capped(self):
        # 100 * (0.5 + 0.5) = 100, then capped
        score = compute_severity(
            flag_type=FlagType.INCITEMENT.value,
            source=FlagSource.AI.value,
            ai_confidence=1.0,
            post_engagement=10_000,   # +20 capped from +100
            co_occurring_count=10,    # +15 capped from +50
        )
        self.assertEqual(score, 100)

    def test_unknown_ai_flag_type_falls_back_to_default_base(self):
        score = compute_severity(
            flag_type="totally_made_up",
            source=FlagSource.AI.value,
            ai_confidence=1.0,
        )
        # default base 50 * 1.0 = 50
        self.assertEqual(score, 50)

"""Unit tests for alerts.services bucketing + email-escalation logic."""
from datetime import timedelta
from unittest import mock

from django.test import TestCase
from django.utils import timezone

from alerts.models import Alert, ContentFlag, KeywordWatchlist
from alerts.services import flag_post_with_keywords, materialize_alert
from core.enums import FlagSource, FlagType
from listening.models import ListeningSession, SocialPost
from signals.models import Signal


def _make_session(name="alerts test session"):
    return ListeningSession.objects.create(
        name=name, flow_type="directed", status="running",
    )


def _make_post(*, content, session, signal=None, post_id=None, engagement=None):
    return SocialPost.objects.create(
        post_id=post_id or f"p-{SocialPost.objects.count() + 1}",
        platform="twitter",
        content=content,
        published_at=timezone.now(),
        listening_session=session,
        signal=signal,
        engagement=engagement or {},
    )


class MaterializeAlertTests(TestCase):
    def setUp(self):
        self.session = _make_session()
        self.signal = Signal.objects.create(
            keyword="subsidy", listening_session=self.session,
        )

    def test_two_flags_same_signal_same_day_bucket_into_one_alert(self):
        post1 = _make_post(content="A", session=self.session, signal=self.signal)
        post2 = _make_post(content="B", session=self.session, signal=self.signal)

        f1 = ContentFlag.objects.create(
            post=post1, flag_type=FlagType.HATE_SPEECH.value,
            source=FlagSource.AI.value, confidence=0.9, severity=70,
        )
        f2 = ContentFlag.objects.create(
            post=post2, flag_type=FlagType.HATE_SPEECH.value,
            source=FlagSource.AI.value, confidence=0.95, severity=85,
        )

        with mock.patch("alerts.services._enqueue_email") as mock_enqueue:
            a1 = materialize_alert(f1)
            a2 = materialize_alert(f2)

        self.assertEqual(a1.pk, a2.pk)
        self.assertEqual(Alert.objects.count(), 1)
        a1.refresh_from_db()
        self.assertEqual(a1.flag_count, 2)
        self.assertEqual(a1.severity, 85)
        # First flag emails (HIGH band, severity 70). Second escalates to CRITICAL (85).
        self.assertEqual(mock_enqueue.call_count, 2)

    def test_same_pair_on_different_days_creates_distinct_alerts(self):
        post1 = _make_post(content="A", session=self.session, signal=self.signal)
        post2 = _make_post(content="B", session=self.session, signal=self.signal)

        f1 = ContentFlag.objects.create(
            post=post1, flag_type=FlagType.HARASSMENT.value,
            source=FlagSource.AI.value, confidence=0.9, severity=60,
        )
        with mock.patch("alerts.services._enqueue_email"):
            materialize_alert(f1)
        # Bump bucket_date back by 1 day on the existing alert
        Alert.objects.update(bucket_date=timezone.now().date() - timedelta(days=1))

        f2 = ContentFlag.objects.create(
            post=post2, flag_type=FlagType.HARASSMENT.value,
            source=FlagSource.AI.value, confidence=0.9, severity=60,
        )
        with mock.patch("alerts.services._enqueue_email"):
            materialize_alert(f2)

        self.assertEqual(Alert.objects.count(), 2)

    def test_email_only_fires_on_band_escalation(self):
        post = _make_post(content="A", session=self.session, signal=self.signal)

        # First flag: severity 45 (MEDIUM) -> emails
        f1 = ContentFlag.objects.create(
            post=post, flag_type=FlagType.HATE_SPEECH.value,
            source=FlagSource.AI.value, confidence=0.5, severity=45,
        )
        with mock.patch("alerts.services._enqueue_email") as enq1:
            materialize_alert(f1)
        self.assertEqual(enq1.call_count, 1)

        # Stamp the alert to mark MEDIUM as already-emailed (mimics the
        # notification task running after the first email enqueued).
        Alert.objects.update(last_emailed_severity_band="medium")

        # Second flag at severity 50 (still MEDIUM) -> no re-email
        f2 = ContentFlag.objects.create(
            post=post, flag_type=FlagType.HATE_SPEECH.value,
            source=FlagSource.AI.value, confidence=0.6, severity=50,
        )
        with mock.patch("alerts.services._enqueue_email") as enq2:
            materialize_alert(f2)
        self.assertEqual(enq2.call_count, 0)

        # Third flag at severity 70 (HIGH) -> re-emails
        f3 = ContentFlag.objects.create(
            post=post, flag_type=FlagType.HATE_SPEECH.value,
            source=FlagSource.AI.value, confidence=0.9, severity=70,
        )
        with mock.patch("alerts.services._enqueue_email") as enq3:
            materialize_alert(f3)
        self.assertEqual(enq3.call_count, 1)

    def test_low_severity_flag_does_not_email(self):
        post = _make_post(content="A", session=self.session, signal=self.signal)
        f = ContentFlag.objects.create(
            post=post, flag_type=FlagType.HARASSMENT.value,
            source=FlagSource.AI.value, confidence=0.1, severity=30,  # LOW
        )
        with mock.patch("alerts.services._enqueue_email") as enq:
            materialize_alert(f)
        self.assertEqual(enq.call_count, 0)


class KeywordFlaggingTests(TestCase):
    def setUp(self):
        self.session = _make_session()
        self.signal = Signal.objects.create(
            keyword="fuel", listening_session=self.session,
        )
        self.watchlist = KeywordWatchlist.objects.create(
            name="Subsidy crisis",
            keywords=["subsidy", "fuel scarcity"],
            base_severity=60,
        )

    def test_keyword_match_creates_flag_and_alert(self):
        post = _make_post(
            content="The subsidy removal is causing fuel scarcity nationwide",
            session=self.session, signal=self.signal,
        )
        with mock.patch("alerts.services._enqueue_email"):
            flags = flag_post_with_keywords(post, watchlists=[self.watchlist])

        self.assertEqual(len(flags), 1)
        flag = flags[0]
        self.assertEqual(flag.flag_type, FlagType.KEYWORD_MATCH.value)
        self.assertEqual(set(flag.matched_terms), {"subsidy", "fuel scarcity"})
        self.assertEqual(flag.severity, 60)  # base 60, no engagement
        self.assertEqual(Alert.objects.count(), 1)

    def test_no_match_creates_no_flag(self):
        post = _make_post(
            content="completely unrelated content",
            session=self.session, signal=self.signal,
        )
        with mock.patch("alerts.services._enqueue_email"):
            flags = flag_post_with_keywords(post, watchlists=[self.watchlist])
        self.assertEqual(flags, [])
        self.assertEqual(ContentFlag.objects.count(), 0)


class AuthorWatchlistTests(TestCase):
    """A watchlist entry "@handle" also flags that account's own posts (post text no longer carries the handle)."""

    def setUp(self):
        self.session = _make_session()
        self.watchlist = KeywordWatchlist.objects.create(name="Accounts", keywords=["@Watched_Account", "subsidy"],
                                                         base_severity=60)

    def post(self, content, author):
        post = _make_post(content=content, session=self.session)
        post.author_username = author
        post.save(update_fields=["author_username"])
        return post

    def flags(self, post):
        with mock.patch("alerts.services._enqueue_email"):
            return flag_post_with_keywords(post, watchlists=[self.watchlist])

    def test_the_author_matches_case_insensitively(self):
        flags = self.flags(self.post("Prices went up again overnight", "watched_account"))
        self.assertEqual([f.matched_terms for f in flags], [["@Watched_Account"]])

    def test_a_post_with_no_text_by_the_author_is_flagged(self):
        self.assertEqual(len(self.flags(self.post("", "WATCHED_ACCOUNT"))), 1)

    def test_text_and_author_matches_are_reported_once(self):
        flags = self.flags(self.post("@watched_account on the subsidy again", "watched_account"))
        self.assertEqual([sorted(f.matched_terms) for f in flags], [["@Watched_Account", "subsidy"]])

    def test_other_authors_and_plain_keywords_do_not_match_the_author(self):
        self.assertEqual(self.flags(self.post("Prices went up again", "someone_else")), [])
        watchlist = KeywordWatchlist.objects.create(name="Plain", keywords=["watched_account"], base_severity=60)
        with mock.patch("alerts.services._enqueue_email"):
            self.assertEqual(flag_post_with_keywords(self.post("Prices", "watched_account"), watchlists=[watchlist]),
                             [])

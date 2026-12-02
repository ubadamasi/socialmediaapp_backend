"""
Service layer for alerts.

Two ingestion paths feed `materialize_alert`:
- `flag_post_with_keywords`  - rule-based, called at ingestion in social_listening
- `flag_ai_post`             - AI-driven, called inside the sentiment_analysis step

`materialize_alert` looks up or creates the bucketed `Alert` and
enqueues an email when severity escalates a band.
"""
from __future__ import annotations

import logging
from typing import Iterable

from django.db import transaction
from django.utils import timezone

from alerts.matchers import find_author_matches, find_matches
from alerts.models import Alert, ContentFlag, KeywordWatchlist
from alerts.severity import EMAIL_THRESHOLD, compute_severity
from core.enums import AlertStatus, FlagSource, FlagType, SeverityBand

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Watchlist snapshot (in-memory cache held by callers, e.g. social_listening)
# ---------------------------------------------------------------------------

def active_watchlist_snapshot() -> list[KeywordWatchlist]:
    """
    Return active watchlists as a single list, evaluated once.

    Callers (e.g. the social_listening flow step) should call this once
    at the top of their loop and reuse the list to avoid hitting the DB
    per post.
    """
    return list(KeywordWatchlist.objects.filter(is_active=True))


# ---------------------------------------------------------------------------
# Flag creation paths
# ---------------------------------------------------------------------------

def flag_post_with_keywords(
    post,
    *,
    watchlists: Iterable[KeywordWatchlist] | None = None,
) -> list[ContentFlag]:
    """
    Match `post.content` against active KeywordWatchlists and create flags.

    A watchlist entry starting with "@" also matches the post's author
    (`author_username`, case-insensitive), so a watched account's own posts
    are flagged.

    `watchlists` may be passed by callers that have already snapshotted
    the active set; otherwise it's loaded fresh.
    """
    if not post:
        return []
    content = post.content or ""
    author = getattr(post, "author_username", "") or ""
    if not content and not author:
        return []

    snapshot = list(watchlists) if watchlists is not None else active_watchlist_snapshot()
    if not snapshot:
        return []

    flags: list[ContentFlag] = []
    engagement = post.total_engagement if hasattr(post, "total_engagement") else 0

    for wl in snapshot:
        matched = find_matches(content, wl.keywords or [], wl.regex_patterns or [])
        matched += [kw for kw in find_author_matches(author, wl.keywords or []) if kw not in matched]
        if not matched:
            continue

        co_occurring = ContentFlag.objects.filter(post=post).exclude(
            flag_type=wl.flag_type
        ).count()
        severity = compute_severity(
            flag_type=wl.flag_type,
            source=FlagSource.KEYWORD.value,
            watchlist_base=wl.base_severity,
            post_engagement=engagement,
            co_occurring_count=co_occurring,
        )

        try:
            with transaction.atomic():
                flag = ContentFlag.objects.create(
                    post=post,
                    flag_type=wl.flag_type,
                    source=FlagSource.KEYWORD.value,
                    confidence=1.0,
                    severity=severity,
                    matched_terms=matched,
                    watchlist=wl,
                )
                materialize_alert(flag)
                flags.append(flag)
        except Exception:
            logger.exception(
                "Failed to create keyword ContentFlag for post %s on watchlist %s",
                post.pk, wl.pk,
            )

    return flags


def flag_ai_post(
    *,
    post,
    flag_type: str,
    confidence: float,
    summary: str = "",
) -> ContentFlag | None:
    """
    Create an AI-sourced ContentFlag and route it through `materialize_alert`.

    Caller is expected to have already gated on a probability threshold
    (≥0.5 today). `flag_type` must be an AI-applicable type.
    """
    if not post:
        return None
    if flag_type not in {
        FlagType.HATE_SPEECH.value,
        FlagType.HARASSMENT.value,
        FlagType.INCITEMENT.value,
    }:
        logger.warning("Refusing to AI-flag with unsupported type: %s", flag_type)
        return None

    engagement = post.total_engagement if hasattr(post, "total_engagement") else 0
    co_occurring = ContentFlag.objects.filter(post=post).exclude(
        flag_type=flag_type
    ).count()
    severity = compute_severity(
        flag_type=flag_type,
        source=FlagSource.AI.value,
        ai_confidence=confidence,
        post_engagement=engagement,
        co_occurring_count=co_occurring,
    )

    try:
        with transaction.atomic():
            flag = ContentFlag.objects.create(
                post=post,
                flag_type=flag_type,
                source=FlagSource.AI.value,
                confidence=float(confidence),
                severity=severity,
                metadata={"summary": (summary or "")[:500]},
            )
            materialize_alert(flag)
            return flag
    except Exception:
        logger.exception(
            "Failed to create AI ContentFlag for post %s (type=%s)", post.pk, flag_type,
        )
        return None


# ---------------------------------------------------------------------------
# Bucketing
# ---------------------------------------------------------------------------

def materialize_alert(flag: ContentFlag) -> Alert:
    """
    Look up or create the bucketed Alert for `flag` and attach it.

    Bucket key: (signal, flag_type, bucket_date). On creation OR severity
    band escalation, an email is enqueued via django-q2 — the email
    function itself enforces the recipient and threshold rules.
    """
    today = timezone.now().date()
    post = flag.post
    signal = post.signal if post else None
    session = post.listening_session if post else None

    with transaction.atomic():
        alert, created = Alert.objects.get_or_create(
            signal=signal,
            flag_type=flag.flag_type,
            bucket_date=today,
            defaults={
                "listening_session": session,
                "severity": flag.severity,
                "flag_count": 0,
                "status": AlertStatus.NEW.value,
            },
        )

        alert.flags.add(flag)
        alert.flag_count = alert.flags.count()
        if flag.severity > alert.severity:
            alert.severity = flag.severity
        # Keep listening_session in sync if a later flag arrives via a
        # different code path with a session value
        if session and not alert.listening_session_id:
            alert.listening_session = session
        alert.save(update_fields=["severity", "flag_count", "listening_session", "updated_at"])

    new_band = SeverityBand.from_score(alert.severity).value
    last_emailed = alert.last_emailed_severity_band

    if (
        alert.severity >= EMAIL_THRESHOLD
        and SeverityBand.rank(new_band) > SeverityBand.rank(last_emailed)
    ):
        _enqueue_email(str(alert.id), new_band)

    return alert


def _enqueue_email(alert_id: str, band: str) -> None:
    """Queue the alert email task via django-q2; falls back to inline send if Q2 missing."""
    try:
        from django_q.tasks import async_task

        async_task(
            "alerts.notifications.send_alert_email",
            alert_id,
            task_name=f"alert_email_{alert_id}_{band}",
        )
    except ImportError:
        logger.warning("Django-Q2 not available; sending alert email synchronously")
        from alerts.notifications import send_alert_email

        send_alert_email(alert_id)
    except Exception:
        logger.exception("Failed to enqueue alert email for %s", alert_id)

"""
Retention and erasure of collected data (NDPA 2023: storage limitation and data-subject rights).

Retention: DATA_RETENTION_DAYS (0 = keep everything, until the NITDA Data Protection Officer sets a period). When
set, the daily purge (Django-Q2 schedule, migration 0004) deletes listening sessions older than that, with everything
collected in them (news articles, social posts and their content flags, signals, analysis and enrichment results,
the flow record), plus stored reports and alerts of the same age. Sessions still pending or running are kept. The
audit trail has its own, separate retention (audit app, at least 12 months).

Erasure: erase_author() removes everything stored about one social-media author (their posts and the flags on them,
profile enrichment about them, stored reports that name them) and can add them to the suppression list so they are
never collected again.
"""
import logging
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import TextField
from django.db.models.functions import Cast
from django.utils import timezone

from alerts.models import Alert
from audit.models import AuditEvent
from audit.services import record
from core.enums import FlowStatus
from enrichment.models import EnrichmentResult
from reporting.models import Report

from .models import AuthorSuppression, ListeningSession, SocialPost

logger = logging.getLogger("sentinel.retention")


def retention_days():
    return max(int(getattr(settings, "DATA_RETENTION_DAYS", 0) or 0), 0)


def purge_expired_collections(dry_run=False):
    """Delete collected data older than DATA_RETENTION_DAYS. Returns {kind: count}, or None when no period is set."""
    days = retention_days()
    if not days:
        logger.info("data retention: DATA_RETENTION_DAYS not set; nothing deleted")
        return None
    cutoff = timezone.now() - timedelta(days=days)
    sessions = ListeningSession.objects.filter(created_at__lt=cutoff).exclude(
        status__in=[FlowStatus.PENDING.value, FlowStatus.RUNNING.value]
    )
    reports = Report.objects.filter(created_at__lt=cutoff)
    alerts = Alert.objects.filter(created_at__lt=cutoff)
    counts = {
        "sessions": sessions.count(),
        "social_posts": SocialPost.objects.filter(listening_session__in=sessions).count(),
        "reports": reports.count(),
        "alerts": alerts.count(),
    }
    if not dry_run and any(counts.values()):
        with transaction.atomic():
            alerts.delete()
            reports.delete()
            sessions.delete()
        record("data.retention_purge", outcome=AuditEvent.Outcome.SUCCESS, actor_email="(scheduled purge)",
               details={"older_than_days": days, "cutoff": cutoff.date().isoformat(), **counts})
    logger.info("data retention: %s %s (older than %s days)", "would delete" if dry_run else "deleted", counts, days)
    return counts


def erase_author(platform, handle, *, suppress=False, reason="", dry_run=False, requested_by=""):
    """Remove everything stored about one author. Returns {kind: count}."""
    handle = AuthorSuppression.normalise(handle)
    if not handle:
        raise ValueError("handle is empty")
    posts = SocialPost.objects.filter(platform=platform, author_username__iexact=handle)
    profiles = EnrichmentResult.objects.filter(target_identifier__iexact=handle)
    reports = Report.objects.annotate(text=Cast("content", TextField())).filter(text__icontains=handle)
    counts = {"social_posts": posts.count(), "enrichment_results": profiles.count(), "reports": reports.count()}
    if not dry_run:
        with transaction.atomic():
            Report.objects.filter(pk__in=list(reports.values_list("pk", flat=True))).delete()
            profiles.delete()
            posts.delete()
            if suppress:
                AuthorSuppression.objects.get_or_create(platform=platform, handle=handle,
                                                        defaults={"reason": reason[:255]})
        record("data.erase_author", outcome=AuditEvent.Outcome.SUCCESS, actor_email=requested_by or "(command)",
               target_type="author", target_id=f"{platform}:{handle}",
               details={**counts, "suppressed": bool(suppress), "reason": reason[:255]})
    return counts

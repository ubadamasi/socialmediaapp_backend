"""Audit retention: the daily purge scheduled by migration 0003 (Django-Q2)."""
import logging
from datetime import timedelta

from django.utils import timezone

from .models import AuditEvent
from .services import retention_days

logger = logging.getLogger("sentinel.audit")


def purge_expired_events(dry_run=False):
    """Delete audit events older than the retention period (at least 366 days). Returns how many."""
    cutoff = timezone.now() - timedelta(days=retention_days())
    expired = AuditEvent.objects.filter(occurred_at__lt=cutoff)
    count = expired.count()
    if not dry_run and count:
        expired.delete()
    logger.info("audit retention: %s %d event(s) older than %s", "would delete" if dry_run else "deleted",
                count, cutoff.date())
    return count


def seal_pending_events():
    """Seal the audit events recorded since the last seal (scheduled every 10 minutes by migration 0005)."""
    from .seals import seal_events

    sealed = 0
    while (seal := seal_events()) is not None:
        sealed += seal.events
    return sealed

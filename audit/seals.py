"""
Tamper evidence for the audit trail: a hash chain of seals over the events (AuditSeal explains the scheme).

seal_events() runs every 10 minutes (Django-Q2 schedule, migration 0005) and seals the events older than a minute
that no seal covers yet; verify_chain() checks every seal against the events and the chain (manage.py
verify_audit_chain). Events removed by the retention purge (older than at least 366 days) are reported as purged,
not as tampering.
"""
import hashlib
import json
import logging
from datetime import timedelta, timezone as dt_timezone

from django.db import connection, transaction
from django.db.models import Q
from django.utils import timezone

from .models import AuditEvent, AuditSeal
from .services import retention_days

logger = logging.getLogger("sentinel.audit")

GENESIS = "0" * 64
GRACE = timedelta(seconds=60)     # events this recent may still be committing in another process: next run
BATCH = 50_000                    # events per seal at most (a backlog takes several runs)
LOCK_ID = 7_314_202_611           # PostgreSQL advisory lock: one sealer at a time, so the chain cannot fork


def canonical(event: AuditEvent) -> bytes:
    """The event as hashed: every recorded field except the actor link (set to NULL when a user is deleted; the
    actor's email, kept, is hashed instead), as compact JSON with sorted keys, times in UTC."""
    return json.dumps({
        "id": str(event.id),
        "occurred_at": event.occurred_at.astimezone(dt_timezone.utc).isoformat(),
        "actor_email": event.actor_email,
        "action": event.action,
        "outcome": event.outcome,
        "method": event.method,
        "path": event.path,
        "status_code": event.status_code,
        "target_type": event.target_type,
        "target_id": event.target_id,
        "ip_address": event.ip_address,
        "user_agent": event.user_agent,
        "details": event.details,
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str).encode("utf-8")


def _digest(events) -> str:
    digest = hashlib.sha256()
    for event in events:
        digest.update(canonical(event))
        digest.update(b"\n")
    return digest.hexdigest()


def _link(previous_hash: str, digest: str, last_occurred_at, last_event_id, count: int) -> str:
    position = f"{last_occurred_at.astimezone(dt_timezone.utc).isoformat()}|{last_event_id}|{count}"
    return hashlib.sha256(f"{previous_hash}|{digest}|{position}".encode()).hexdigest()


def _after(seal):
    """Events after a seal's position, in chain order."""
    events = AuditEvent.objects.order_by("occurred_at", "id")
    if seal is None:
        return events
    return events.filter(Q(occurred_at__gt=seal.last_occurred_at)
                         | Q(occurred_at=seal.last_occurred_at, id__gt=seal.last_event_id))


def seal_events(max_events: int | None = None):
    """Seal the unsealed events older than a minute (at most BATCH per seal). Returns the new seal, or None when there
    was nothing to seal."""
    max_events = max_events or BATCH
    cutoff = timezone.now() - GRACE
    with transaction.atomic():
        if connection.vendor == "postgresql":
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(%s)", [LOCK_ID])
        last = AuditSeal.objects.order_by("-id").first()
        batch = list(_after(last).filter(occurred_at__lte=cutoff)[:max_events])
        if not batch:
            return None
        tail, previous = batch[-1], (last.hash if last else GENESIS)
        digest = _digest(batch)
        seal = AuditSeal.objects.create(
            first_occurred_at=batch[0].occurred_at, last_occurred_at=tail.occurred_at, last_event_id=tail.id,
            events=len(batch), digest=digest,
            previous_hash=previous, hash=_link(previous, digest, tail.occurred_at, tail.id, len(batch)))
    logger.info("audit seal %s: %d event(s), hash %s", seal.id, seal.events, seal.hash[:16])
    return seal


def verify_chain() -> dict:
    """
    Check every seal: its link to the previous one, and its digest against the events now in its range. A seal
    whose range reaches back past the retention period may have lost events to the retention purge; if it has, it
    can no longer be recomputed and is counted as purged. Anywhere else a missing, changed or extra event is
    tampering. Returns a report; report["ok"] is False at the first broken seal, which report["problems"] names.
    """
    seals = list(AuditSeal.objects.order_by("id"))
    purge_cutoff = timezone.now() - timedelta(days=retention_days())
    report = {"ok": True, "seals": len(seals), "verified": 0, "events_verified": 0, "purged": 0, "problems": [],
              "unsealed": None, "last_hash": seals[-1].hash if seals else None}
    previous = None
    for seal in seals:
        expected_previous = previous.hash if previous else GENESIS
        if seal.previous_hash != expected_previous or seal.hash != _link(
                seal.previous_hash, seal.digest, seal.last_occurred_at, seal.last_event_id, seal.events):
            report["problems"].append(f"seal {seal.id}: chain link broken (a seal was changed, removed or inserted)")
            report["ok"] = False
            return report
        events = list(_after(previous).filter(Q(occurred_at__lt=seal.last_occurred_at)
                                              | Q(occurred_at=seal.last_occurred_at, id__lte=seal.last_event_id)))
        if len(events) == seal.events and _digest(events) == seal.digest:
            report["verified"] += 1
            report["events_verified"] += len(events)
        elif len(events) < seal.events and seal.first_occurred_at < purge_cutoff:
            report["purged"] += 1
        else:
            report["problems"].append(
                f"seal {seal.id} (events {seal.first_occurred_at:%Y-%m-%d %H:%M:%S} to "
                f"{seal.last_occurred_at:%Y-%m-%d %H:%M:%S}): {len(events)} event(s) now, {seal.events} sealed, "
                f"content {'different' if len(events) == seal.events else 'not comparable'}: events were changed, "
                f"removed or inserted after sealing")
            report["ok"] = False
            return report
        previous = seal
    report["unsealed"] = _after(previous).count()
    return report

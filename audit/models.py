"""
The audit trail: one row per security-relevant action (sign-in, MFA, and every change made or data exported
through the API), recording who, what, to what, from where and with what outcome.

Rows are append-only. The application never updates or deletes them; the retention purge (audit.tasks) removes
rows older than AUDIT_RETENTION_DAYS, never fewer than 12 months. On PostgreSQL a trigger (migration 0002) enforces
the same at the database: no UPDATE except detaching a deleted user, no DELETE of rows younger than 365 days, no
TRUNCATE.
"""
import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class AuditEvent(models.Model):
    class Outcome(models.TextChoices):
        SUCCESS = "success", "Success"
        FAILURE = "failure", "Failure"
        DENIED = "denied", "Denied"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    occurred_at = models.DateTimeField(default=timezone.now, db_index=True)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Who acted; empty for anonymous requests and once the user is deleted (actor_email remains).",
    )
    actor_email = models.CharField(max_length=254, blank=True, help_text="The actor's email at the time.")
    action = models.CharField(max_length=100, db_index=True, help_text="<resource>.<action>, e.g. flows.initiate")
    outcome = models.CharField(max_length=10, choices=Outcome.choices, db_index=True)
    method = models.CharField(max_length=10, blank=True)
    path = models.CharField(max_length=255, blank=True)
    status_code = models.PositiveSmallIntegerField(null=True, blank=True)
    target_type = models.CharField(max_length=64, blank=True)
    target_id = models.CharField(max_length=64, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)
    details = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "audit_events"
        ordering = ["-occurred_at"]
        indexes = [
            models.Index(fields=["actor", "-occurred_at"], name="audit_actor_time_idx"),
            models.Index(fields=["action", "-occurred_at"], name="audit_action_time_idx"),
        ]

    def __str__(self):
        return f"{self.occurred_at:%Y-%m-%d %H:%M:%S} {self.actor_email or 'anonymous'} {self.action} {self.outcome}"

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise PermissionError("Audit events are append-only.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionError("Audit events are append-only; only the retention purge removes expired events.")


class AuditSeal(models.Model):
    """
    A link in the audit trail's hash chain: tamper evidence for the events (NITDA software development guideline:
    tamper-evident, cryptographic audit logs). Each sealing run (audit.seals.seal_events, every 10 minutes) takes
    the events recorded since the previous seal, in (occurred_at, id) order, hashes them (digest), and chains the
    result to the previous seal: hash = SHA-256(previous hash, digest, position, count). `manage.py
    verify_audit_chain` recomputes every link from the events: an event changed, removed or slipped in after it was
    sealed breaks that seal, and a changed seal breaks every later link. Seals are append-only, like the events.
    """

    id = models.BigAutoField(primary_key=True)
    sealed_at = models.DateTimeField(default=timezone.now)
    first_occurred_at = models.DateTimeField(help_text="Time of the first event covered.")
    last_occurred_at = models.DateTimeField(help_text="Position of the last event covered (with last_event_id).")
    last_event_id = models.UUIDField()
    events = models.PositiveIntegerField(help_text="How many events this seal covers.")
    digest = models.CharField(max_length=64, help_text="SHA-256 over the covered events' canonical forms.")
    previous_hash = models.CharField(max_length=64)
    hash = models.CharField(max_length=64, unique=True)

    class Meta:
        db_table = "audit_seals"
        ordering = ["id"]

    def __str__(self):
        return f"seal {self.id}: {self.events} event(s) to {self.last_occurred_at:%Y-%m-%d %H:%M:%S} {self.hash[:12]}"

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise PermissionError("Audit seals are append-only.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionError("Audit seals are append-only.")

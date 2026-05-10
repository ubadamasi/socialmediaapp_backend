"""
Email notifications for alerts.

`send_alert_email` is invoked as a django-q2 async task by
`alerts.services._enqueue_email`. It resolves recipients (per-watchlist
override → global env-var fallback), renders both plaintext and HTML
bodies, sends via Django's `send_mail` (which goes through the
configured backend — Resend in production via django-anymail), and
stamps the alert's `last_emailed_severity_band` so re-emails only
happen on band escalation.
"""
from __future__ import annotations

import logging

from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string

from alerts.models import Alert
from core.enums import FlagType, SeverityBand

logger = logging.getLogger(__name__)


# Hex colours used in the HTML email's severity badge.
_BAND_COLOURS = {
    SeverityBand.LOW.value: "#6c757d",       # grey
    SeverityBand.MEDIUM.value: "#f59e0b",    # amber
    SeverityBand.HIGH.value: "#ef4444",      # red
    SeverityBand.CRITICAL.value: "#991b1b",  # dark red
}


def send_alert_email(alert_id: str) -> dict:
    """Send an email for the given alert and stamp the high-water band."""
    try:
        alert = Alert.objects.select_related("signal", "listening_session").get(
            id=alert_id
        )
    except Alert.DoesNotExist:
        logger.warning("Alert %s not found; skipping email", alert_id)
        return {"status": "skipped", "reason": "not_found"}

    recipients = _resolve_recipients(alert)
    if not recipients:
        logger.warning("Alert %s has no recipients; skipping email", alert.id)
        return {"status": "skipped", "reason": "no_recipients"}

    band = SeverityBand.from_score(alert.severity).value
    subject = (
        f"[Sentinel] {band.upper()} {alert.flag_type} alert: {_target_label(alert)}"
    )
    plain_body = _render_body(alert, band)
    html_body = _render_html_body(alert, band)

    send_mail(
        subject=subject,
        message=plain_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=recipients,
        fail_silently=False,
        html_message=html_body,
    )

    Alert.objects.filter(pk=alert.pk).update(last_emailed_severity_band=band)
    logger.info(
        "Alert %s emailed to %d recipient(s) at band=%s",
        alert.id, len(recipients), band,
    )
    return {"status": "sent", "recipients": len(recipients), "band": band}


# ---------------------------------------------------------------------------
# Recipient resolution
# ---------------------------------------------------------------------------

def _resolve_recipients(alert: Alert) -> list[str]:
    """
    Recipient routing:
      1. Keyword-match alerts: union of `notification_emails` from any
         watchlist with non-empty overrides among the alert's flags.
      2. Otherwise: global ALERT_NOTIFICATION_EMAILS from settings.
    """
    if alert.flag_type == FlagType.KEYWORD_MATCH.value:
        watchlist_email_lists = list(
            alert.flags.exclude(watchlist__isnull=True)
            .values_list("watchlist__notification_emails", flat=True)
        )
        flat = [
            email
            for emails in watchlist_email_lists
            if emails
            for email in emails
            if email
        ]
        if flat:
            # Preserve uniqueness while keeping first-seen order
            seen: set[str] = set()
            unique: list[str] = []
            for e in flat:
                if e not in seen:
                    seen.add(e)
                    unique.append(e)
            return unique

    return list(getattr(settings, "ALERT_NOTIFICATION_EMAILS", []) or [])


# ---------------------------------------------------------------------------
# Rendering helpers
# ---------------------------------------------------------------------------

def _target_label(alert: Alert) -> str:
    if alert.signal_id and alert.signal:
        return f"signal '{alert.signal.keyword}'"
    if alert.listening_session_id and alert.listening_session:
        return f"session '{alert.listening_session.name}'"
    return "unattributed"


def _render_body(alert: Alert, band: str) -> str:
    lines = [
        f"Severity: {alert.severity}/100 ({band.upper()})",
        f"Flag type: {alert.flag_type}",
        f"Bucket date: {alert.bucket_date.isoformat()}",
        f"Flags in bucket: {alert.flag_count}",
        f"Target: {_target_label(alert)}",
        "",
        f"Alert ID: {alert.id}",
        "",
        "View this alert in Sentinel for full context, sample posts, and "
        "to acknowledge or resolve.",
    ]
    return "\n".join(lines)


def _render_html_body(alert: Alert, band: str) -> str:
    """Render the HTML email body via Django's template engine."""
    flag_type_label = alert.flag_type.replace("_", " ").title()
    return render_to_string(
        "alerts/email/alert_notification.html",
        {
            "alert_id": str(alert.id),
            "severity": alert.severity,
            "band": band,
            "band_label": band.upper(),
            "band_color": _BAND_COLOURS.get(band, _BAND_COLOURS[SeverityBand.MEDIUM.value]),
            "flag_type": alert.flag_type,
            "flag_type_label": flag_type_label,
            "flag_count": alert.flag_count,
            "bucket_date": alert.bucket_date.isoformat(),
            "target_label": _target_label(alert),
            "from_watchlist": alert.flag_type == FlagType.KEYWORD_MATCH.value,
        },
    )

"""
Reset a user's two-step sign-in (lost phone and no recovery codes). They enrol again at their next sign-in if their
role requires it. On the server: bash deploy/dc.sh manage reset_mfa --email someone@example.org
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from audit.models import AuditEvent
from audit.services import record
from mfa import services


class Command(BaseCommand):
    help = "Remove a user's authenticator and recovery codes."

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True)

    def handle(self, *args, email, **options):
        user = get_user_model().objects.filter(email__iexact=email.strip()).first()
        if user is None:
            raise CommandError(f"No user {email}.")
        services.reset(user)
        record("auth.mfa.reset", outcome=AuditEvent.Outcome.SUCCESS, actor_email="(management command)",
               target_type="user", target_id=str(user.pk), details={"user_email": user.email})
        self.stdout.write(f"Two-step sign-in reset for {user.email}.")

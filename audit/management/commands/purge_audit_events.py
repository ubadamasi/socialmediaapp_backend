from django.core.management.base import BaseCommand

from audit.services import retention_days
from audit.tasks import purge_expired_events


class Command(BaseCommand):
    help = "Delete audit events older than AUDIT_RETENTION_DAYS (never fewer than 366 days). Runs daily on its own."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Only count what would be deleted.")

    def handle(self, *args, dry_run, **options):
        count = purge_expired_events(dry_run=dry_run)
        verb = "Would delete" if dry_run else "Deleted"
        self.stdout.write(f"{verb} {count} audit event(s) older than {retention_days()} days.")

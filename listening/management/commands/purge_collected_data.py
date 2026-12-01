from django.core.management.base import BaseCommand

from listening.retention import purge_expired_collections, retention_days


class Command(BaseCommand):
    help = "Delete collected data older than DATA_RETENTION_DAYS (runs daily on its own once a period is set)."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Only count what would be deleted.")

    def handle(self, *args, dry_run, **options):
        counts = purge_expired_collections(dry_run=dry_run)
        if counts is None:
            self.stdout.write("DATA_RETENTION_DAYS is not set: nothing deleted.")
            return
        verb = "Would delete" if dry_run else "Deleted"
        self.stdout.write(f"{verb} (older than {retention_days()} days): "
                          + ", ".join(f"{k} {v}" for k, v in counts.items()))

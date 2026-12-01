"""
Data-subject request for one social-media author (NDPA 2023 erasure / objection):

    manage.py erase_author --platform twitter --handle someone --dry-run
    manage.py erase_author --platform twitter --handle someone --suppress --reason "DSR-2026-014" --requested-by dpo@...

Removes their posts (and the content flags on them), profile enrichment about them and stored reports that name them;
--suppress also stops future collection of their posts. Recorded in the audit trail.
"""
from django.core.management.base import BaseCommand, CommandError

from core.enums import Platform
from listening.retention import erase_author


class Command(BaseCommand):
    help = "Remove everything stored about one social-media author; optionally stop collecting them."

    def add_arguments(self, parser):
        parser.add_argument("--platform", required=True, choices=[p.value for p in Platform])
        parser.add_argument("--handle", required=True)
        parser.add_argument("--suppress", action="store_true", help="Never collect this author's posts again.")
        parser.add_argument("--reason", default="", help="Request reference, kept with the suppression.")
        parser.add_argument("--requested-by", default="", help="Who asked (recorded in the audit trail).")
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, platform, handle, suppress, reason, requested_by, dry_run, **options):
        try:
            counts = erase_author(platform, handle, suppress=suppress, reason=reason, dry_run=dry_run,
                                  requested_by=requested_by)
        except ValueError as exc:
            raise CommandError(str(exc))
        verb = "Would remove" if dry_run else "Removed"
        self.stdout.write(f"{verb} for {platform}:@{handle.lstrip('@').lower()}: "
                          + ", ".join(f"{k} {v}" for k, v in counts.items())
                          + ("; suppressed from future collection" if suppress and not dry_run else ""))

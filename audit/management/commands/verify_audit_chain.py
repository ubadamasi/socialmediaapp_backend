"""
Verify the audit trail's hash chain (audit.seals): every seal's link and digest against the events.

    python manage.py verify_audit_chain          (exit status 1 if the chain is broken)
    python manage.py verify_audit_chain --seal   (seal the pending events first)

Prints the latest seal hash: record it outside the platform (e.g. in the monthly operations report) so that even a
rewrite of the whole chain would be detected.
"""
from django.core.management.base import BaseCommand, CommandError

from audit.seals import seal_events, verify_chain


class Command(BaseCommand):
    help = "Verify the audit trail's hash chain."

    def add_arguments(self, parser):
        parser.add_argument("--seal", action="store_true", help="Seal pending events (older than a minute) first.")

    def handle(self, *args, **options):
        if options["seal"]:
            while seal_events():
                pass
        report = verify_chain()
        self.stdout.write(
            f"{report['seals']} seal(s): {report['verified']} verified ({report['events_verified']} events), "
            f"{report['purged']} beyond the retention period and purged; "
            f"{report['unsealed'] if report['unsealed'] is not None else '?'} event(s) not yet sealed.")
        if report["last_hash"]:
            self.stdout.write(f"Latest seal hash: {report['last_hash']}")
        if not report["ok"]:
            raise CommandError("AUDIT CHAIN BROKEN: " + "; ".join(report["problems"]))
        self.stdout.write(self.style.SUCCESS("Audit chain intact."))

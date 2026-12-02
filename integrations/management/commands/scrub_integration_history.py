"""
Bring stored history in line with the single integration service (integrations/history.py explains every change).
<bsa> below is the BeeSoft Social API's repository.

    python manage.py scrub_integration_history --terms-file <bsa>/ops/legacy-terms.txt
        --models-file <bsa>/ops/legacy-models.json --categories-file <bsa>/ops/legacy-categories.json
                                                dry run: counts, record ids and new values; nothing is written
    ... --apply --requested-by ops@example.org write (take a database backup first), with an audit event before the
                                                first write and another at the end (FAILURE when an error or Ctrl-C
                                                stops it); refused when the audit trail cannot be written, and a
                                                non-zero exit when the final event could not be recorded after all
    ... --only errors --only categories        some kinds only (errors, provenance, payloads, categories)
    ... --terms-file - < legacy-terms.txt      the terms from stdin (e.g. into a container with no copy of the file)

Without a terms file the errors are skipped, and without a models file the provenance; the categories map defaults to
Sentinel's own. The command prints no term, former model name or old text.
"""
import json
import sys

from django.core.management.base import BaseCommand, CommandError

from integrations.history import (
    DEFAULT_BATCH_SIZE,
    KINDS,
    AuditUnavailableError,
    HistoryScrub,
    ScrubInputError,
    parse_category_map,
    parse_model_map,
    parse_terms,
    run_scrub,
)


class Command(BaseCommand):
    help = ("Rewrite stored error text, AI provenance, raw payloads and news categories from before the BeeSoft "
            "Social API. A dry run unless --apply is given.")
    stealth_options = ("stdin",)

    def add_arguments(self, parser):
        parser.add_argument("--terms-file", default="",
                            help="Terms naming former services, one per line ('-' reads stdin). Needed for errors.")
        parser.add_argument("--models-file", default="",
                            help="JSON map of former model name to model alias. Needed for provenance.")
        parser.add_argument("--categories-file", default="",
                            help="JSON map of stored news category to neutral category (default: Sentinel's own)")
        parser.add_argument("--only", action="append", choices=KINDS, default=None,
                            help="Only this kind of change (repeatable; default: all)")
        parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE,
                            help=f"Rows per batch and transaction (default {DEFAULT_BATCH_SIZE})")
        parser.add_argument("--apply", action="store_true", help="Write the changes (default: dry run)")
        parser.add_argument("--requested-by", default="", help="Who asked for the scrub (email), for the audit events")

    def handle(self, *args, **options):
        stdin = options.get("stdin") or sys.stdin
        try:
            terms = parse_terms(self._read(options["terms_file"], "terms", stdin)) if options["terms_file"] else None
            model_map = (parse_model_map(self._json(options["models_file"], "models"))
                         if options["models_file"] else None)
            category_map = (parse_category_map(self._json(options["categories_file"], "categories"))
                            if options["categories_file"] else parse_category_map())
            scrub = HistoryScrub(terms=terms, model_map=model_map, category_map=category_map,
                                 kinds=options["only"] or KINDS, batch_size=options["batch_size"],
                                 apply=options["apply"], progress=self.stdout.write)
        except ScrubInputError as exc:
            raise CommandError(str(exc)) from None

        categories_source = "file" if options["categories_file"] else "built-in"
        mode = "applying" if scrub.apply else "dry run, nothing is written (--apply writes)"
        self.stdout.write(f"Integration history scrub: {mode}")
        models = f"{len(model_map)} entries" if model_map else "none"
        self.stdout.write(f"Inputs: {scrub.terms} term(s); models map: {models}; categories map: {categories_source} "
                          f"({len(scrub.category_map)} values); batch size {scrub.batch_size}")
        try:
            result = run_scrub(scrub, requested_by=options["requested_by"], categories_source=categories_source)
        except AuditUnavailableError as exc:
            raise CommandError(str(exc)) from None
        self._report(result)
        if result.apply and not result.audit_recorded:
            raise CommandError("the changes above were written but their audit event could not be recorded (see the "
                               "log); record them in the audit trail by hand")

    @staticmethod
    def _read(path: str, what: str, stdin) -> str:
        if path == "-":
            return stdin.read()
        try:
            with open(path, encoding="utf-8-sig") as handle:
                return handle.read()
        except (OSError, UnicodeDecodeError) as exc:
            raise ScrubInputError(f"cannot read the {what} file ({type(exc).__name__})") from None

    def _json(self, path: str, what: str):
        if path == "-":
            raise ScrubInputError(f"only the terms can be read from stdin, not the {what} file")
        try:
            return json.loads(self._read(path, what, None))
        except json.JSONDecodeError:
            raise ScrubInputError(f"the {what} file is not valid JSON") from None

    def _report(self, result):
        verb = "changed" if result.apply else "to change"
        for kind in KINDS:
            columns = [c for c in result.columns if c.kind == kind]
            if kind in result.skipped:
                self.stdout.write(f"{kind}: skipped ({result.skipped[kind]})")
                continue
            if not columns:
                continue
            self.stdout.write(f"{kind}:")
            width = max(len(c.label) for c in columns)
            for column in columns:
                line = f"  {column.label:<{width}}  {column.changed:>8} {verb}"
                if column.unmapped:
                    line += f"; {column.unmapped} row(s) with values not in the map, kept as they are"
                self.stdout.write(line)
            for column in columns:
                for pk, sample in column.samples:
                    self.stdout.write(f"    e.g. {column.label} {pk}" + (f": {sample}" if sample else ""))
        if result.apply and result.audit_recorded:
            self.stdout.write(self.style.SUCCESS(f"Done: {result.total} value(s) changed; audit event recorded."))
        elif result.apply:
            self.stderr.write(self.style.ERROR(f"Done: {result.total} value(s) changed; the audit event could NOT "
                                               "be recorded."))
        else:
            self.stdout.write(f"Dry run: {result.total} value(s) would change. Nothing was written.")

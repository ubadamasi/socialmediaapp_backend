"""
Bringing what earlier versions of Sentinel stored in line with the platform as it is now, where one integration
service (the BeeSoft Social API) stands between Sentinel and every external source. Run with
`manage.py scrub_integration_history`: a dry run by default.

Four kinds of change, each selectable on its own (--only):

errors      Error text that names a former external service (matched by the terms of a terms file, case-insensitive):
            flow executions (error_message, error_step), listening sessions (error_message), failed analyses (summary
            and raw_result["error"]), the copies of that text in stored report snapshots (reporting_report.content,
            error_message), and Django-Q task results. A text that mentions a term keeps only Sentinel's own leading
            wrappers ("Step <name> failed: ", then the steps' "Failed to initialize ...: ", "Signal discovery failed: ",
            "AI discovery failed, using fallback. Error: ", "Narrative analysis failed: ", "Failed for category|keyword
            X: " and the like); everything after them, the former service's own text included (its hosts, URLs and
            error JSON, whether or not they contain a term), becomes "external service error (detail removed)". A
            failed analysis's summary repeats the start of its error, cut short (narratives: 200 characters), so it
            goes the same way whenever the error mentions a term, even where the cut left no term in it. A task
            result that mentions a term is blanked.
provenance  Analysis results whose raw_result["ai"] has the old {"provider", "model", "task"} shape get the current
            one: {"service": "beesoft-social-api", "task", "model": <alias from the models map, else "legacy-pre-bsa">,
            "build": null}.
payloads    Items' raw payloads as the former services returned them (news_articles.raw_data, social_posts.raw_data,
            enrichment_results.raw_result) become {"service": "beesoft-social-api", "legacy": true}. Payloads stored by
            the current version, empty ones and synthetic load-test data are kept.
categories  News categories stored in an earlier vocabulary (news_articles.category, and news_categories in flow
            schedule, flow execution and listening session configurations) become the neutral ones, and those
            configurations' country is lower-cased ("ng" when empty), as the flows now read them.

The terms and the models map are files kept in the BeeSoft Social API's repository (ops/), so Sentinel's code names
no former service; the categories map defaults to Sentinel's own. Nothing old is reported: the output gives counts,
record ids and the new values (which keep no text of a former service), and the audit events (on apply) record
counts and settings only. --apply records an audit event (data.integration_history_scrub.started) before its first
write and refuses to start unless it can; when the run ends it records data.integration_history_scrub (with the
started event's id): SUCCESS with the counts, or FAILURE with the counts of the batches written before it stopped (on
any exception, Ctrl-C included). A run ended without an exception (SIGTERM, SIGKILL) leaves the started event alone in
the audit trail.

Rows are read in primary-key order, batch_size at a time, and each batch is written in its own transaction; a batch
whose transaction is rolled back is not counted. A rewritten row no longer matches, so a second run finds nothing to
change and an interrupted run can simply be repeated. Text columns are written with bulk_update and payloads with
update(), so updated_at keeps its value.
"""
import base64
import binascii
import logging
import re
import zlib
from contextlib import nullcontext
from dataclasses import dataclass, field
from typing import Callable, Iterable, Optional

from django.contrib.auth import get_user_model
from django.db import DatabaseError, transaction
from django.db.models import Q, TextField
from django.db.models.functions import Cast

from integrations.client import SERVICE_ID
from integrations.services.news import DEFAULT_COUNTRY, LEGACY_CATEGORIES, NEWS_CATEGORIES

logger = logging.getLogger("sentinel.integrations.history")

KINDS = ("errors", "provenance", "payloads", "categories")
# What follows Sentinel's own wrappers in an error text that mentions a term.
REDACTED = "external service error (detail removed)"
LEGACY_MODEL = "legacy-pre-bsa"
LEGACY_PAYLOAD = {"service": SERVICE_ID, "legacy": True}
BLANK_TASK_RESULT = ""
DEFAULT_BATCH_SIZE = 1000
MIN_TERM_LENGTH = 3
SAMPLES = 3
SAMPLE_LENGTH = 160
PROGRESS_EVERY = 20  # batches
AUDIT_ACTION = "data.integration_history_scrub"
AUDIT_STARTED_ACTION = f"{AUDIT_ACTION}.started"
AUDIT_TARGET = "integration_history"
DEFAULT_ACTOR = "(command)"

# Text the scrub writes: no term may occur in it, or a second run would match its own output.
_WRITTEN_TEXTS = (REDACTED, SERVICE_ID, LEGACY_MODEL, "legacy")
# A model alias as the service accepts it (e.g. "bsa-ai-1").
_ALIAS_RE = re.compile(r"[a-z][a-z0-9-]{1,31}")
_COUNTRY_RE = re.compile(r"[a-z]{2}")
# Sentinel's own wrappers at the start of a stored error text (the flow engine's "Step <name> failed: ", then the
# steps' and earlier integration modules' own prefixes, any number of them): the only part of a text that mentions a
# term which the scrub keeps.
_KEPT_PREFIX_RE = re.compile(
    r"(?:Step [a-z_]{1,40} failed: )?"
    r"(?:(?:"
    r"Failed to initialize [A-Za-z ]{1,40}"
    r"|(?:AI )?(?:[Ss]ignal discovery|[Nn]arrative analysis|[Ss]entiment analysis) failed"
    r"|AI discovery failed, using fallback\. Error"
    r"|Failed for (?:category|keyword) [^:\r\n]{1,100}"
    r"|Failed to (?:discover signals|analyze sentiment|analyze narratives|fetch news|search news|fetch latest news"
    r"|scrape profile|scrape thread)"
    r"): )*"
)
TASK_FOR_ANALYSIS = {"signal_discovery": "discovery", "sentiment": "sentiment", "narrative": "narrative"}
# Report snapshot keys whose text is error text, and the summaries a failed analysis was stored with.
_REPORT_ERROR_KEYS = ("error", "error_message", "error_step")
_REPORT_SUMMARY_KEYS = ("summary", "ai_summary")
_FAILURE_SUMMARY_PREFIXES = ("AI discovery failed", "Narrative analysis failed")


class ScrubInputError(ValueError):
    """A terms, models or categories file the scrub cannot use. The message never repeats the file's content."""


class AuditUnavailableError(RuntimeError):
    """--apply was asked for but no audit event can be written, so nothing is changed."""


# --- inputs ------------------------------------------------------------------------------------------------------

def parse_terms(text: str) -> list[str]:
    """
    The terms of a terms file: one per line, matched case-insensitively as substrings; blank lines and lines starting
    with "#" are ignored. Refuses terms shorter than MIN_TERM_LENGTH and terms that occur in the text the scrub writes.
    """
    terms: list[str] = []
    for number, line in enumerate(text.splitlines(), 1):
        term = line.strip().lower()
        if not term or term.startswith("#"):
            continue
        if len(term) < MIN_TERM_LENGTH:
            raise ScrubInputError(f"the term on line {number} is shorter than {MIN_TERM_LENGTH} characters")
        if any(term in written for written in _WRITTEN_TEXTS):
            raise ScrubInputError(f"the term on line {number} occurs in the text the scrub writes, "
                                  "so a second run would match its own output")
        if term not in terms:
            terms.append(term)
    if not terms:
        raise ScrubInputError("the terms file has no terms")
    return terms


def _model_key(name) -> str:
    return str(name or "").strip().lower().removeprefix("models/")


def parse_model_map(data) -> dict[str, str]:
    """The models map ({former model name: model alias}), keyed by lower-case name."""
    if not isinstance(data, dict) or not data:
        raise ScrubInputError("the models file must be a JSON object of model name to model alias")
    mapping = {}
    for number, (name, alias) in enumerate(data.items(), 1):
        if not _model_key(name) or not isinstance(alias, str) or not _ALIAS_RE.fullmatch(alias):
            raise ScrubInputError(f"entry {number} of the models file does not map a model name to a model alias "
                                  "(e.g. bsa-ai-1)")
        mapping[_model_key(name)] = alias
    return mapping


def parse_category_map(data=None) -> dict[str, str]:
    """
    The categories map ({stored value: neutral category}), keyed by lower-case value, always including the neutral
    categories themselves. Without data, Sentinel's own map of earlier values.
    """
    source = LEGACY_CATEGORIES if data is None else data
    if not isinstance(source, dict):
        raise ScrubInputError("the categories file must be a JSON object of stored value to news category")
    mapping = {category: category for category in NEWS_CATEGORIES}
    for value, category in source.items():
        key = str(value).strip().lower()
        if not key or category not in NEWS_CATEGORIES:
            raise ScrubInputError(f"the categories file maps {str(value)[:40]!r} to something other than a news "
                                  f"category ({', '.join(NEWS_CATEGORIES)})")
        mapping[key] = category
    return mapping


# --- text --------------------------------------------------------------------------------------------------------

class TextScrubber:
    """Finds the terms in error text and removes the text around them."""

    def __init__(self, terms: Iterable[str]):
        self.terms = list(terms)
        if not self.terms:
            raise ScrubInputError("no terms")
        alternatives = "|".join(re.escape(t) for t in sorted(self.terms, key=len, reverse=True))
        self._mention_re = re.compile(f"(?i:{alternatives})")

    def mentions(self, text) -> bool:
        return isinstance(text, str) and bool(self._mention_re.search(text))

    def scrub(self, text):
        """
        Unchanged without a term. Otherwise only Sentinel's own leading wrappers are kept and the rest becomes REDACTED:
        a former service's error text names it in more ways than a terms file can list (hosts, URLs, error types).
        """
        return self.redact(text) if self.mentions(text) else text

    def redact(self, text: str) -> str:
        """Only Sentinel's own leading wrappers of the text, then REDACTED (REDACTED alone if they mention a term)."""
        prefix = _KEPT_PREFIX_RE.match(text).group(0)
        return REDACTED if self.mentions(prefix) else prefix + REDACTED


def _pickled_text(raw) -> str:
    """
    A stored Django-Q result (base64 of a pickle) as searchable text, without unpickling it: a pickle keeps its
    strings as UTF-8, so a term in the result's text appears as it is.
    """
    if not raw:
        return ""
    try:
        data = base64.b64decode(raw)
    except (binascii.Error, ValueError):
        return str(raw)
    if data[:1] != b"\x80":  # not a pickle as such: a compressed one
        try:
            data = zlib.decompress(data)
        except zlib.error:
            pass
    return data.decode("utf-8", errors="ignore")


def _one_line(value: str) -> str:
    value = " ".join(str(value).split())
    return value if len(value) <= SAMPLE_LENGTH else value[:SAMPLE_LENGTH - 3] + "..."


def normalise_news_config(config, mapping: dict[str, str]):
    """
    (config, unmapped): a flow configuration with its news categories mapped (duplicates removed) and its country
    lower-cased ("ng" when empty), and how many values could not be mapped (kept as they are).
    """
    if not isinstance(config, dict):
        return config, 0
    new = dict(config)
    unmapped = 0
    if "country" in new:
        country = new["country"]
        value = ""
        if country is None or isinstance(country, str):
            value = (country or "").strip().lower() or DEFAULT_COUNTRY
        if _COUNTRY_RE.fullmatch(value):
            new["country"] = value
        else:
            unmapped += 1
    categories = new.get("news_categories")
    if isinstance(categories, list):
        mapped = []
        for category in categories:
            value = mapping.get(category.strip().lower()) if isinstance(category, str) else None
            if value is None:
                unmapped += 1
                value = category
            if value not in mapped:
                mapped.append(value)
        new["news_categories"] = mapped
    return new, unmapped


# --- results -----------------------------------------------------------------------------------------------------

@dataclass
class Column:
    """What the scrub changed (or would change) in one column."""

    kind: str
    table: str
    column: str
    changed: int = 0
    unmapped: int = 0  # rows with values not in the map, kept as they are
    samples: list = field(default_factory=list)  # (record id, new value)

    @property
    def label(self) -> str:
        return f"{self.table}.{self.column}"

    def add(self, pk, sample: str = ""):
        self.changed += 1
        if len(self.samples) < SAMPLES:
            self.samples.append((str(pk), _one_line(sample)))


@dataclass
class ScrubResult:
    apply: bool
    columns: list = field(default_factory=list)
    skipped: dict = field(default_factory=dict)  # kind -> reason
    audit_recorded: Optional[bool] = None  # when applying: whether the audit event was written

    def column(self, kind: str, model, column: str) -> Column:
        entry = Column(kind=kind, table=model._meta.db_table, column=column)
        self.columns.append(entry)
        return entry

    def counts(self) -> dict:
        counts: dict = {}
        for entry in self.columns:
            counts.setdefault(entry.kind, {})[entry.label] = entry.changed
        return counts

    def unmapped(self) -> dict:
        return {entry.label: entry.unmapped for entry in self.columns if entry.unmapped}

    def checkpoint(self) -> list:
        """The counts as they are, for restore() to bring back when a batch's transaction is rolled back."""
        return [(entry, entry.changed, entry.unmapped, list(entry.samples)) for entry in self.columns]

    @staticmethod
    def restore(checkpoint: list):
        for entry, changed, unmapped, samples in checkpoint:
            entry.changed, entry.unmapped, entry.samples = changed, unmapped, samples

    @property
    def total(self) -> int:
        return sum(entry.changed for entry in self.columns)


# --- the scrub ---------------------------------------------------------------------------------------------------

class HistoryScrub:
    """
    One run over the stored history. With apply=False (the default) nothing is written: the result says what would
    change.
    """

    def __init__(self, *, terms: Optional[Iterable[str]] = None, model_map: Optional[dict] = None,
                 category_map: Optional[dict] = None, kinds: Iterable[str] = KINDS,
                 batch_size: int = DEFAULT_BATCH_SIZE, apply: bool = False,
                 progress: Optional[Callable[[str], None]] = None):
        kinds = list(dict.fromkeys(kinds))
        unknown = [k for k in kinds if k not in KINDS]
        if unknown:
            raise ScrubInputError(f"unknown kind(s): {', '.join(unknown)} (use {', '.join(KINDS)})")
        if batch_size < 1:
            raise ScrubInputError("the batch size must be at least 1")
        self.scrubber = TextScrubber(terms) if terms else None
        self.terms = len(self.scrubber.terms) if self.scrubber else 0
        self.model_map = model_map
        self.category_map = category_map if category_map is not None else parse_category_map()
        self.kinds = [k for k in KINDS if k in kinds]
        self.batch_size = batch_size
        self.apply = apply
        self.progress = progress or (lambda message: None)
        self.result = ScrubResult(apply=apply)

    def run(self) -> ScrubResult:
        for kind in self.kinds:
            if kind == "errors" and self.scrubber is None:
                self.result.skipped[kind] = "no --terms-file given"
                continue
            if kind == "provenance" and not self.model_map:
                self.result.skipped[kind] = "no --models-file given"
                continue
            getattr(self, f"_{kind}")()
        return self.result

    # -- batching --

    def _batches(self, queryset, fields: Iterable[str], handle: Callable[[list], None], label: str):
        """Hand handle() the matching rows, batch_size at a time in primary-key order, each batch in a transaction
        (with its rows locked) when applying. A batch that fails is not counted: its transaction is rolled back."""
        pk_name = queryset.model._meta.pk.name
        fields = [pk_name, *fields]
        last = None
        batches = 0
        while True:
            checkpoint = self.result.checkpoint()
            try:
                with transaction.atomic() if self.apply else nullcontext():
                    page = queryset.order_by(pk_name)
                    if last is not None:
                        page = page.filter(pk__gt=last)
                    if self.apply:
                        page = page.select_for_update()
                    rows = list(page.only(*fields)[:self.batch_size])
                    if not rows:
                        return
                    handle(rows)
            except BaseException:
                self.result.restore(checkpoint)
                raise
            last = rows[-1].pk
            batches += 1
            if batches % PROGRESS_EVERY == 0:
                self.progress(f"  {label}: {batches} batches of {self.batch_size} read")

    def _save(self, model, rows: list, fields: list[str]):
        if self.apply and rows:
            model.objects.bulk_update(rows, fields, batch_size=self.batch_size)

    def _text_columns(self, model, fields: list[str]):
        """Error text columns: rows where any of the fields mentions a term (in the database), rewritten in Python."""
        columns = {name: self.result.column("errors", model, name) for name in fields}
        matches = Q()
        for name in fields:
            for term in self.scrubber.terms:
                matches |= Q(**{f"{name}__icontains": term})

        def handle(rows):
            changed = []
            for row in rows:
                touched = False
                for name in fields:
                    old = getattr(row, name)
                    new = self.scrubber.scrub(old)
                    if new != old:
                        setattr(row, name, new)
                        columns[name].add(row.pk, new)
                        touched = True
                if touched:
                    changed.append(row)
            self._save(model, changed, fields)

        self._batches(model.objects.filter(matches), fields, handle, model._meta.db_table)

    # -- errors --

    def _errors(self):
        from analysis.models import AnalysisResult
        from flows.models import FlowExecution
        from listening.models import ListeningSession

        self._text_columns(FlowExecution, ["error_message", "error_step"])
        self._text_columns(ListeningSession, ["error_message"])
        self._failed_analyses(AnalysisResult)
        self._report_snapshots()
        self._task_results()

    def _failed_analyses(self, model):
        summary = self.result.column("errors", model, "summary")
        error = self.result.column("errors", model, 'raw_result["error"]')

        def handle(rows):
            changed = []
            for row in rows:
                touched = False
                raw = row.raw_result
                old_error = raw.get("error") if isinstance(raw, dict) else None
                # A failure summary repeats the start of the error, cut short, so it can keep the former service's
                # text without reaching a term: it goes whenever the error mentions one (or a past run removed it).
                error_hit = self.scrubber.mentions(old_error) or str(old_error or "").endswith(REDACTED)
                if error_hit and isinstance(row.summary, str) and row.summary.startswith(_FAILURE_SUMMARY_PREFIXES):
                    new_summary = self.scrubber.redact(row.summary)
                else:
                    new_summary = self.scrubber.scrub(row.summary)
                if new_summary != row.summary:
                    row.summary = new_summary
                    summary.add(row.pk, new_summary)
                    touched = True
                new_error = self.scrubber.scrub(old_error) if isinstance(raw, dict) else None
                if isinstance(raw, dict) and new_error != old_error:
                    row.raw_result = {**raw, "error": new_error}
                    error.add(row.pk, new_error)
                    touched = True
                if touched:
                    changed.append(row)
            self._save(model, changed, ["summary", "raw_result"])

        self._batches(model.objects.filter(raw_result__has_key="error"), ["summary", "raw_result"], handle,
                      model._meta.db_table)

    def _report_snapshots(self):
        from reporting.models import Report

        content = self.result.column("errors", Report, "content")
        message = self.result.column("errors", Report, "error_message")

        def handle(rows):
            changed = []
            for row in rows:
                touched = False
                new_content = self._scrub_snapshot(row.content)
                if new_content != row.content:
                    row.content = new_content
                    content.add(row.pk, "error text in the snapshot rewritten")
                    touched = True
                new_message = self.scrubber.scrub(row.error_message)
                if new_message != row.error_message:
                    row.error_message = new_message
                    message.add(row.pk, new_message)
                    touched = True
                if touched:
                    changed.append(row)
            self._save(Report, changed, ["content", "error_message"])

        queryset = Report.objects.filter(Q(content__isnull=False) | ~Q(error_message=""))
        self._batches(queryset, ["content", "error_message"], handle, Report._meta.db_table)

    def _scrub_snapshot(self, value, key=None):
        """A report snapshot with its error text (and copied failure summaries) scrubbed; other text is kept."""
        if isinstance(value, dict):
            return {k: self._scrub_snapshot(v, k) for k, v in value.items()}
        if isinstance(value, list):
            return [self._scrub_snapshot(v, key) for v in value]
        if isinstance(value, str) and (key in _REPORT_ERROR_KEYS or (
                key in _REPORT_SUMMARY_KEYS and value.startswith(_FAILURE_SUMMARY_PREFIXES))):
            return self.scrubber.scrub(value)
        return value

    def _task_results(self):
        from django_q.models import Task

        column = self.result.column("errors", Task, "result")

        def handle(rows):
            ids = [row.pk for row in rows if self.scrubber.mentions(_pickled_text(row.raw_result))]
            for pk in ids:
                column.add(pk, "(blank)")
            if self.apply and ids:
                Task.objects.filter(pk__in=ids).update(result=BLANK_TASK_RESULT)

        # The raw column (base64 of a pickle) is searched as it is: results are never unpickled here.
        queryset = Task.objects.annotate(raw_result=Cast("result", output_field=TextField()))
        self._batches(queryset, [], handle, Task._meta.db_table)

    # -- provenance --

    def _provenance(self):
        from analysis.models import AnalysisResult

        column = self.result.column("provenance", AnalysisResult, 'raw_result["ai"]')

        def handle(rows):
            changed = []
            for row in rows:
                ai = row.raw_result.get("ai") if isinstance(row.raw_result, dict) else None
                if not isinstance(ai, dict) or "provider" not in ai:
                    continue
                task = ai.get("task") if ai.get("task") in TASK_FOR_ANALYSIS.values() \
                    else TASK_FOR_ANALYSIS.get(row.analysis_type)
                alias = self.model_map.get(_model_key(ai.get("model"))) or LEGACY_MODEL
                row.raw_result = {**row.raw_result,
                                  "ai": {"service": SERVICE_ID, "task": task, "model": alias, "build": None}}
                column.add(row.pk, f"model {alias}")
                changed.append(row)
            self._save(AnalysisResult, changed, ["raw_result"])

        self._batches(AnalysisResult.objects.filter(raw_result__ai__has_key="provider"),
                      ["raw_result", "analysis_type"], handle, AnalysisResult._meta.db_table)

    # -- payloads --

    def _payloads(self):
        from enrichment.models import EnrichmentResult
        from listening.models import NewsArticle, SocialPost

        for model, name in ((NewsArticle, "raw_data"), (SocialPost, "raw_data"), (EnrichmentResult, "raw_result")):
            self._payload_column(model, name)

    def _payload_column(self, model, name: str):
        column = self.result.column("payloads", model, name)
        current = Q(**{f"{name}__has_key": "service"}) & Q(**{f"{name}__service": SERVICE_ID})
        queryset = (model.objects.exclude(**{name: {}})
                    .exclude(current)
                    .exclude(**{f"{name}__has_key": "synthetic"}))
        if not self.apply:
            column.changed = queryset.count()
            column.samples = [(str(pk), "") for pk in queryset.order_by("pk").values_list("pk", flat=True)[:SAMPLES]]
            return

        def handle(rows):
            ids = [row.pk for row in rows]
            model.objects.filter(pk__in=ids).update(**{name: LEGACY_PAYLOAD})
            for pk in ids:
                column.add(pk)

        self._batches(queryset, [], handle, model._meta.db_table)

    # -- categories --

    def _categories(self):
        from flows.models import FlowExecution, FlowSchedule
        from listening.models import ListeningSession, NewsArticle

        self._article_categories(NewsArticle)
        for model in (FlowSchedule, FlowExecution, ListeningSession):
            self._config_categories(model)

    def _article_categories(self, model):
        column = self.result.column("categories", model, "category")

        def handle(rows):
            changed = []
            for row in rows:
                new = self.category_map.get(row.category.strip().lower())
                if new is None:
                    column.unmapped += 1
                elif new != row.category:
                    row.category = new
                    column.add(row.pk, new)
                    changed.append(row)
            self._save(model, changed, ["category"])

        queryset = model.objects.exclude(category__in=NEWS_CATEGORIES).exclude(category="")
        self._batches(queryset, ["category"], handle, model._meta.db_table)

    def _config_categories(self, model):
        column = self.result.column("categories", model, "config")

        def handle(rows):
            changed = []
            for row in rows:
                new, unmapped = normalise_news_config(row.config, self.category_map)
                if unmapped:
                    column.unmapped += 1
                if new != row.config:
                    row.config = new
                    column.add(row.pk, f"news_categories {new.get('news_categories')}, country {new.get('country')}")
                    changed.append(row)
            self._save(model, changed, ["config"])

        queryset = model.objects.filter(Q(config__has_key="news_categories") | Q(config__has_key="country"))
        self._batches(queryset, ["config"], handle, model._meta.db_table)


# --- running it, with the audit event ----------------------------------------------------------------------------

def _actor(requested_by: str):
    if not requested_by:
        return None
    return get_user_model().objects.filter(email__iexact=requested_by).first()


def audit_details(scrub: HistoryScrub, *, with_counts: bool = True, **extra) -> dict:
    """What the audit events record: counts and settings only, never a term, a model name or old text."""
    counts = {"counts": scrub.result.counts(), "unmapped": scrub.result.unmapped(),
              "skipped": scrub.result.skipped} if with_counts else {}
    return {
        "kinds": scrub.kinds,
        **counts,
        "batch_size": scrub.batch_size,
        "terms": scrub.terms,
        "models_map_entries": len(scrub.model_map or {}),
        **extra,
    }


def check_audit_ready() -> None:
    """Raise AuditUnavailableError when audit events cannot be written here (e.g. the audit tables are missing)."""
    from audit.models import AuditEvent

    try:
        AuditEvent.objects.exists()
    except DatabaseError:
        raise AuditUnavailableError("the audit trail cannot be written in this database (are the audit migrations "
                                    "applied?); nothing was changed") from None


def run_scrub(scrub: HistoryScrub, *, requested_by: str = "", categories_source: str = "built-in") -> ScrubResult:
    """
    Run the scrub. When it applies, record an audit event (AUDIT_STARTED_ACTION) before anything is written, and
    refuse to start (AuditUnavailableError) when it cannot be written; then one event at the end: SUCCESS with the
    counts, or FAILURE with the counts of the batches written so far when the run stops on any exception (Ctrl-C
    included), which is raised again. The result's audit_recorded says whether the final event was written.
    """
    from audit.models import AuditEvent
    from audit.services import record

    if not scrub.apply:
        return scrub.run()
    check_audit_ready()
    actor = _actor(requested_by)

    def audit(action, outcome, details):
        return record(action, outcome=outcome, actor=actor, actor_email=requested_by or DEFAULT_ACTOR,
                      target_type=AUDIT_TARGET, details=details)

    started = audit(AUDIT_STARTED_ACTION, AuditEvent.Outcome.SUCCESS,
                    audit_details(scrub, with_counts=False, categories_map=categories_source))
    if started is None:
        raise AuditUnavailableError("the audit trail cannot be written (the event for the start of the run could not "
                                    "be recorded; see the log); nothing was changed")
    run = {"categories_map": categories_source, "started_event": str(started.pk)}
    try:
        result = scrub.run()
    except BaseException as exc:  # Ctrl-C too: the batches written before it stay written, so they are recorded
        audit(AUDIT_ACTION, AuditEvent.Outcome.FAILURE, audit_details(scrub, **run, error=type(exc).__name__))
        raise
    event = audit(AUDIT_ACTION, AuditEvent.Outcome.SUCCESS, audit_details(scrub, **run))
    result.audit_recorded = event is not None
    logger.info("integration history scrub applied: %s value(s) changed", result.total)
    if event is None:
        logger.error("integration history scrub applied but its audit event could not be recorded")
    return result

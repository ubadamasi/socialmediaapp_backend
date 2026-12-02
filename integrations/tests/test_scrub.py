"""
manage.py scrub_integration_history (integrations/history.py) on fixtures for every target. The terms, model names and
payloads are neutral stand-ins ("acmenews", "acme-model-2", ...): the real lists live in the BeeSoft Social API's
repository (ops/).
"""
import io
import json
import shutil
import tempfile
import uuid
from datetime import time
from pathlib import Path
from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import DatabaseError
from django.test import SimpleTestCase, TestCase
from django.utils import timezone
from django_q.models import Task

from analysis.models import AnalysisResult
from audit import services as audit_services
from audit.models import AuditEvent
from enrichment.models import EnrichmentResult
from flows.models import FlowExecution, FlowSchedule
from integrations import history
from integrations.history import (
    AUDIT_ACTION,
    AUDIT_STARTED_ACTION,
    REDACTED,
    HistoryScrub,
    ScrubInputError,
    TextScrubber,
    parse_category_map,
    parse_model_map,
    parse_terms,
)
from listening.models import ListeningSession, NewsArticle, SocialPost
from reporting.models import Report

TERMS = "# former services, one per line\nacmenews\n\nacme-ai\nacme social\nacmescrape.example\nACMENEWS\n"
MODELS = {"acme-model-2": "bsa-ai-1", "acme-model-1": "legacy-pre-bsa"}
CATEGORIES = {"business": "economy", "top": "other", "crime": "security"}
SECRET_WORDS = ("acmenews", "acme-ai", "acme social", "acmescrape", "acme-model")

KEY_ERROR = ("Step news_ingestion failed: Failed to initialize news provider: ACMENEWS_API_KEY not configured in "
             "settings")
KEY_ERROR_AFTER = ("Step news_ingestion failed: Failed to initialize news provider: external service error (detail "
                   "removed)")
API_ERROR = ("Step signal_discovery failed: Signal discovery failed: Failed to discover signals: additionalProperties "
             "is not supported in the Acme-AI API.")
API_ERROR_AFTER = ("Step signal_discovery failed: Signal discovery failed: Failed to discover signals: external "
                   "service error (detail removed)")
DISCOVERY_FAILURE = "Failed to discover signals: 429 from https://api.acme-ai.example/v1/models/x:generate, retry"
DISCOVERY_FAILURE_AFTER = "Failed to discover signals: external service error (detail removed)"
# The former service's error JSON names it in ways no terms file lists: its hosts, URLs and error types.
QUOTA_ERROR = ("Step narrative_analysis failed: Narrative analysis failed: Failed to analyze narratives: 429 "
               "RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'Acme-AI quota exceeded', 'details': "
               "[{'@type': 'type.vendorapis.example/vendor.rpc.QuotaFailure', 'violations': [{'quotaId': "
               "'RequestsPerDayPerProject-FreeTier'}]}, {'links': [{'url': 'https://usage.vendor.example/rate'}]}]}}")
RESIDUE = ("vendorapis", "QuotaFailure", "FreeTier", "usage.vendor", "RESOURCE_EXHAUSTED", "429")
# A narrative failure as the flow stores it: the summary holds the error cut at 200 characters, here before the term.
NARRATIVE_ERROR = ("Failed to analyze narratives: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You "
                   "exceeded your current quota, please check your plan and billing details. For more information on "
                   "this error, head to: https://ai.acme-ai.example/docs/rate-limits.'}}")
NARRATIVE_SUMMARY_AFTER = f"Narrative analysis failed: Failed to analyze narratives: {REDACTED}"


class TextScrubberTests(SimpleTestCase):
    def setUp(self):
        self.scrubber = TextScrubber(parse_terms(TERMS))

    def test_only_sentinels_own_leading_wrappers_are_kept(self):
        self.assertEqual(self.scrubber.scrub(KEY_ERROR), KEY_ERROR_AFTER)
        self.assertEqual(self.scrubber.scrub(API_ERROR), API_ERROR_AFTER)
        self.assertEqual(self.scrubber.scrub(DISCOVERY_FAILURE), DISCOVERY_FAILURE_AFTER)
        self.assertEqual(self.scrubber.scrub(f"AI discovery failed, using fallback. Error: {DISCOVERY_FAILURE}"),
                         f"AI discovery failed, using fallback. Error: {DISCOVERY_FAILURE_AFTER}")
        self.assertEqual(self.scrubber.scrub("Step social_listening failed: Failed to initialize the social search "
                                             "service: ACME SOCIAL down"),
                         f"Step social_listening failed: Failed to initialize the social search service: {REDACTED}")
        self.assertEqual(self.scrubber.scrub("Failed for category business: acmenews said no"),
                         f"Failed for category business: {REDACTED}")

    def test_the_rest_goes_even_where_it_names_no_term(self):
        scrubbed = self.scrubber.scrub(QUOTA_ERROR)
        self.assertEqual(scrubbed, "Step narrative_analysis failed: Narrative analysis failed: Failed to analyze "
                                   f"narratives: {REDACTED}")
        for residue in RESIDUE:
            self.assertNotIn(residue, scrubbed)

    def test_without_a_known_wrapper_the_whole_text_goes(self):
        for text in ("see acmescrape.example.", "Generation failed: acme-ai timeout",
                     "Failed for keyword acmenews: boom"):  # the kept part would name a term itself
            with self.subTest(text):
                self.assertEqual(self.scrubber.scrub(text), REDACTED)

    def test_text_without_a_term_is_unchanged(self):
        for text in ("OTHER_API_KEY not configured", "Terminated by user", "", None, 42):
            self.assertEqual(self.scrubber.scrub(text), text)

    def test_the_output_never_mentions_a_term_and_a_second_pass_changes_nothing(self):
        for text in (KEY_ERROR, API_ERROR, DISCOVERY_FAILURE, QUOTA_ERROR, "xacmenewsx", "ACMENEWS_ACME-AI",
                     "a acme-ai thing"):
            once = self.scrubber.scrub(text)
            self.assertFalse(self.scrubber.mentions(once), once)
            self.assertEqual(self.scrubber.scrub(once), once)


class InputTests(SimpleTestCase):
    def test_terms_skip_comments_blank_lines_and_duplicates(self):
        self.assertEqual(parse_terms(TERMS), ["acmenews", "acme-ai", "acme social", "acmescrape.example"])

    def test_terms_that_would_match_the_scrubs_own_output_are_refused(self):
        for text in ("service", "external", "detail rem", "beesoft", "legacy", "ab", "# only a comment\n"):
            with self.assertRaises(ScrubInputError, msg=text):
                parse_terms(text)

    def test_the_models_map_needs_aliases_and_never_repeats_a_model_name(self):
        self.assertEqual(parse_model_map({"Models/ACME-Model-2": "bsa-ai-1"}), {"acme-model-2": "bsa-ai-1"})
        for data in ({"acme-model-2": "Not An Alias"}, {"": "bsa-ai-1"}, [], {}):
            with self.assertRaises(ScrubInputError) as raised:
                parse_model_map(data)
            self.assertNotIn("acme", str(raised.exception))

    def test_the_categories_map_needs_neutral_categories(self):
        mapping = parse_category_map(CATEGORIES)
        self.assertEqual(mapping["business"], "economy")
        self.assertEqual(mapping["politics"], "politics")
        with self.assertRaises(ScrubInputError):
            parse_category_map({"business": "finance"})
        self.assertEqual(parse_category_map()["science"], "technology")  # Sentinel's own map by default

    def test_unknown_kinds_and_batch_sizes_are_refused(self):
        with self.assertRaises(ScrubInputError):
            HistoryScrub(kinds=["everything"])
        with self.assertRaises(ScrubInputError):
            HistoryScrub(batch_size=0)


class ScrubCommandTests(TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / "terms.txt").write_text(TERMS, encoding="utf-8")
        (self.tmp / "models.json").write_text(json.dumps(MODELS), encoding="utf-8")
        (self.tmp / "categories.json").write_text(json.dumps(CATEGORIES), encoding="utf-8")
        self.files = {"terms_file": str(self.tmp / "terms.txt"), "models_file": str(self.tmp / "models.json"),
                      "categories_file": str(self.tmp / "categories.json")}
        now = timezone.now()

        # errors
        self.session = ListeningSession.objects.create(
            name="s1", flow_type="autonomous", error_message=KEY_ERROR,
            config={"news_categories": ["politics", "business", "economy"], "country": "NG"})
        self.execution = FlowExecution.objects.create(
            listening_session=self.session, flow_type="autonomous", error_message=KEY_ERROR,
            error_step="news_ingestion", config={"news_categories": ["business"], "country": ""})
        self.api_session = ListeningSession.objects.create(name="s2", flow_type="autonomous", error_message=API_ERROR)
        self.clean_session = ListeningSession.objects.create(
            name="s3", flow_type="directed", error_message="Terminated by user",
            description="Watching acme social chatter",  # user-written text is never touched
            config={"news_categories": ["politics"], "country": "ng"})
        self.clean_execution = FlowExecution.objects.create(
            listening_session=self.clean_session, flow_type="directed",
            error_message="Step news_ingestion failed: NOT NULL constraint failed: news_articles.description",
            error_step="news_ingestion", config={"news_categories": ["politics"], "country": "ng"})
        self.failed_analysis = AnalysisResult.objects.create(
            analysis_type="signal_discovery", listening_session=self.session,
            summary=f"AI discovery failed, using fallback. Error: {DISCOVERY_FAILURE}",
            raw_result={"error": DISCOVERY_FAILURE, "fallback": True})
        self.ai_output = AnalysisResult.objects.create(
            analysis_type="narrative", listening_session=self.session,
            summary="Posts welcomed the acme-ai launch.", raw_result={"themes": ["launch"]})
        self.failed_task = Task.objects.create(
            id=uuid.uuid4().hex, name="flow_1", func="flows.tasks_runner.execute_flow", started=now, stopped=now,
            success=False, attempt_count=1,
            result="boom : Traceback (most recent call last):\n  File \"/srv/site-packages/acmenews/client.py\"")
        self.other_task = Task.objects.create(
            id=uuid.uuid4().hex, name="flow_2", func="flows.tasks_runner.execute_flow", started=now, stopped=now,
            success=False, attempt_count=1, result="Task exceeded maximum timeout value (600 seconds)")
        self.done_task = Task.objects.create(
            id=uuid.uuid4().hex, name="enrich_1", func="signals.tasks.enrich", started=now, stopped=now,
            success=True, attempt_count=1, result={"error": "Scraping provider unavailable: ACMESCRAPE.EXAMPLE down"})
        self.report = Report.objects.create(
            name="r1", template="session_summary", status="completed", error_message="",
            content={"flow": {"error_message": KEY_ERROR, "error_step": "news_ingestion"},
                     "summary": {"ai_summary": f"AI discovery failed, using fallback. Error: {DISCOVERY_FAILURE}"},
                     "narratives": {"summary": "Posts welcomed the acme-ai launch."},
                     "posts": [{"content": "I love acme social"}]})
        self.failed_report = Report.objects.create(
            name="r2", template="trend_report", status="failed", error_message="Generation failed: acme-ai timeout")
        # provenance
        self.old_provenance = AnalysisResult.objects.create(
            analysis_type="signal_discovery", listening_session=self.session,
            raw_result={"keywords": ["fuel"],
                        "ai": {"provider": "acme-ai", "model": "acme-model-2", "task": "discovery"}})
        self.unknown_model = AnalysisResult.objects.create(
            analysis_type="narrative", listening_session=self.session,
            raw_result={"ai": {"provider": "acme-ai", "model": "models/acme-model-9"}})
        self.new_provenance = AnalysisResult.objects.create(
            analysis_type="sentiment", listening_session=self.session,
            raw_result={"ai": {"service": "beesoft-social-api", "task": "sentiment", "model": "bsa-ai-2",
                               "build": "3f9a1c2b7d4e"}})
        # payloads and categories
        self.vendor_article = self.article("a1", "business", {"article_id": "a1", "source_priority": 3})
        self.new_article = self.article("a2", "politics", {"service": "beesoft-social-api", "request_id": "r1"})
        self.synthetic_article = self.article("a3", "Top", {"synthetic": True})
        self.empty_article = self.article("a4", "weather", {})
        self.foreign_service_article = self.article("a5", "", {"service": "another", "x": 1})
        self.vendor_post = self.post("p1", {"snippet": "hello", "source": "x"})
        self.new_post = self.post("p2", {"service": "beesoft-social-api", "request_id": "r2"})
        self.empty_post = self.post("p3", {})
        self.vendor_enrichment = EnrichmentResult.objects.create(
            enrichment_type="profile", platform="twitter", target_identifier="someone", listening_session=self.session,
            raw_result={"demo": True})
        self.new_enrichment = EnrichmentResult.objects.create(
            enrichment_type="thread", platform="twitter", target_identifier="https://x.com/a/status/1",
            listening_session=self.session, raw_result={"service": "beesoft-social-api", "request_id": "r3"})
        self.schedule = FlowSchedule.objects.create(
            name="daily", flow_type="autonomous", frequency="daily", time_of_day=time(6, 0),
            config={"news_categories": ["business", "top", "weather", "economy"], "country": "NG"})

    def article(self, article_id, category, raw_data):
        return NewsArticle.objects.create(
            article_id=article_id, title="t", source_name="Daily", source_url="https://news.example/1",
            published_at=timezone.now(), category=category, listening_session=self.session, raw_data=raw_data)

    def post(self, post_id, raw_data):
        return SocialPost.objects.create(
            post_id=post_id, platform="twitter", content="text", author_id="1", author_username="someone",
            published_at=timezone.now(), post_url="https://x.com/someone/status/1", listening_session=self.session,
            raw_data=raw_data)

    def scrub(self, *args, **options):
        out = io.StringIO()
        call_command("scrub_integration_history", *args, stdout=out, **{**self.files, **options})
        return out.getvalue()

    def snapshot(self):
        rows = {}
        for model, fields in ((FlowExecution, ("error_message", "error_step", "config", "updated_at")),
                              (ListeningSession, ("error_message", "description", "config")),
                              (AnalysisResult, ("summary", "raw_result")),
                              (NewsArticle, ("category", "raw_data")),
                              (SocialPost, ("raw_data",)),
                              (EnrichmentResult, ("raw_result",)),
                              (Report, ("content", "error_message")),
                              (FlowSchedule, ("config",)),
                              (Task, ("result",))):
            for row in model.objects.all():
                rows[(model.__name__, str(row.pk))] = [getattr(row, name) for name in fields]
        return rows

    def refresh(self, *objects):
        for obj in objects:
            obj.refresh_from_db()

    # dry run

    def test_dry_run_changes_nothing_reports_counts_and_records_no_audit_event(self):
        before = self.snapshot()
        out = self.scrub()
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(AuditEvent.objects.filter(action__startswith=AUDIT_ACTION).exists())
        self.assertIn("dry run", out)
        self.assertRegex(out, r"flow_executions\.error_message\s+1 to change")
        self.assertRegex(out, r"listening_sessions\.error_message\s+2 to change")
        self.assertRegex(out, r"news_articles\.raw_data\s+2 to change")
        self.assertRegex(out, r"social_posts\.raw_data\s+1 to change")
        self.assertRegex(out, r"django_q_task\.result\s+2 to change")
        self.assertRegex(out, r'analysis_results\.raw_result\["ai"\]\s+2 to change')
        self.assertIn(KEY_ERROR_AFTER, out)  # samples show the new text
        for word in SECRET_WORDS:
            self.assertNotIn(word, out.lower())

    def test_dry_run_counts_match_what_apply_changes(self):
        def counts(apply):
            scrub = HistoryScrub(terms=parse_terms(TERMS), model_map=parse_model_map(MODELS),
                                 category_map=parse_category_map(CATEGORIES), apply=apply)
            return history.run_scrub(scrub).counts()

        dry = counts(apply=False)
        self.assertEqual(sum(sum(kind.values()) for kind in dry.values()), 20)
        self.assertEqual(counts(apply=True), dry)

    # apply: each target

    def test_error_text_is_rewritten_and_other_text_kept(self):
        updated_at = self.execution.updated_at
        self.scrub(apply=True)
        self.refresh(self.session, self.execution, self.api_session, self.clean_session, self.clean_execution)
        self.assertEqual(self.execution.error_message, KEY_ERROR_AFTER)
        self.assertEqual(self.execution.error_step, "news_ingestion")
        self.assertEqual(self.execution.updated_at, updated_at)
        self.assertEqual(self.session.error_message, KEY_ERROR_AFTER)
        self.assertEqual(self.api_session.error_message, API_ERROR_AFTER)
        self.assertEqual(self.clean_session.error_message, "Terminated by user")
        self.assertEqual(self.clean_session.description, "Watching acme social chatter")
        self.assertTrue(self.clean_execution.error_message.endswith("news_articles.description"))

    def test_failed_analyses_are_rewritten_and_ai_output_kept(self):
        self.scrub(apply=True)
        self.refresh(self.failed_analysis, self.ai_output)
        self.assertEqual(self.failed_analysis.summary,
                         f"AI discovery failed, using fallback. Error: {DISCOVERY_FAILURE_AFTER}")
        self.assertEqual(self.failed_analysis.raw_result, {"error": DISCOVERY_FAILURE_AFTER, "fallback": True})
        self.assertEqual(self.ai_output.summary, "Posts welcomed the acme-ai launch.")

    def test_report_snapshots_lose_error_text_but_keep_content(self):
        self.scrub(apply=True)
        self.refresh(self.report, self.failed_report)
        self.assertEqual(self.report.content["flow"],
                         {"error_message": KEY_ERROR_AFTER, "error_step": "news_ingestion"})
        self.assertEqual(self.report.content["summary"]["ai_summary"],
                         f"AI discovery failed, using fallback. Error: {DISCOVERY_FAILURE_AFTER}")
        self.assertEqual(self.report.content["narratives"]["summary"], "Posts welcomed the acme-ai launch.")
        self.assertEqual(self.report.content["posts"], [{"content": "I love acme social"}])
        self.assertEqual(self.failed_report.error_message, REDACTED)

    def test_a_failure_summary_cut_short_goes_with_its_error(self):
        def narrative_failure(error, summary=None):
            return AnalysisResult.objects.create(
                analysis_type="narrative", listening_session=self.session,
                summary=summary or f"Narrative analysis failed: {error[:200]}", raw_result={"error": error})

        self.assertGreater(NARRATIVE_ERROR.find("acme-ai"), 200)
        cut_before = narrative_failure(NARRATIVE_ERROR)
        self.assertFalse(TextScrubber(parse_terms(TERMS)).mentions(cut_before.summary))
        pad = "x" * (200 - len("Failed to analyze narratives: ") - 4)
        cut_inside = narrative_failure(f"Failed to analyze narratives: {pad}acme-ai is down: 503 UNAVAILABLE")
        self.assertTrue(cut_inside.summary.endswith("acme"))
        # Applied by an earlier version: the error already scrubbed, the summary left as it was.
        applied_before = narrative_failure(f"Failed to analyze narratives: {REDACTED}",
                                           summary=f"Narrative analysis failed: {NARRATIVE_ERROR[:200]}")
        no_term = narrative_failure("Failed to analyze narratives: 503 UNAVAILABLE, try again later")

        self.assertRegex(self.scrub(only=["errors"]), r"analysis_results\.summary\s+4 to change")
        self.scrub(apply=True, only=["errors"])
        self.refresh(cut_before, cut_inside, applied_before, no_term)
        for row in (cut_before, cut_inside, applied_before):
            self.assertEqual(row.summary, NARRATIVE_SUMMARY_AFTER)
            self.assertEqual(row.raw_result["error"], f"Failed to analyze narratives: {REDACTED}")
            for residue in ("RESOURCE_EXHAUSTED", "quota", "429", "acme", "x" * 20):
                self.assertNotIn(residue, row.summary)
        self.assertEqual(no_term.summary, "Narrative analysis failed: Failed to analyze narratives: 503 UNAVAILABLE, "
                                          "try again later")
        self.assertIn("Dry run: 0 value(s) would change", self.scrub(only=["errors"]))

    def test_task_results_that_mention_a_term_are_blanked(self):
        self.scrub(apply=True)
        self.refresh(self.failed_task, self.other_task, self.done_task)
        self.assertEqual(self.failed_task.result, "")
        self.assertEqual(self.done_task.result, "")
        self.assertEqual(self.other_task.result, "Task exceeded maximum timeout value (600 seconds)")

    def test_old_provenance_is_mapped_through_the_models_map(self):
        self.scrub(apply=True)
        self.refresh(self.old_provenance, self.unknown_model, self.new_provenance)
        self.assertEqual(self.old_provenance.raw_result, {
            "keywords": ["fuel"],
            "ai": {"service": "beesoft-social-api", "task": "discovery", "model": "bsa-ai-1", "build": None}})
        self.assertEqual(self.unknown_model.raw_result["ai"],
                         {"service": "beesoft-social-api", "task": "narrative", "model": "legacy-pre-bsa",
                          "build": None})
        self.assertEqual(self.new_provenance.raw_result["ai"]["build"], "3f9a1c2b7d4e")

    def test_former_payloads_become_a_legacy_marker(self):
        self.scrub(apply=True)
        legacy = {"service": "beesoft-social-api", "legacy": True}
        for obj, field, expected in (
                (self.vendor_article, "raw_data", legacy),
                (self.foreign_service_article, "raw_data", legacy),
                (self.new_article, "raw_data", {"service": "beesoft-social-api", "request_id": "r1"}),
                (self.synthetic_article, "raw_data", {"synthetic": True}),
                (self.empty_article, "raw_data", {}),
                (self.vendor_post, "raw_data", legacy),
                (self.new_post, "raw_data", {"service": "beesoft-social-api", "request_id": "r2"}),
                (self.empty_post, "raw_data", {}),
                (self.vendor_enrichment, "raw_result", legacy),
                (self.new_enrichment, "raw_result", {"service": "beesoft-social-api", "request_id": "r3"})):
            obj.refresh_from_db()
            self.assertEqual(getattr(obj, field), expected, obj.pk)

    def test_categories_and_countries_are_mapped(self):
        out = self.scrub(apply=True)
        self.refresh(self.vendor_article, self.synthetic_article, self.empty_article, self.new_article,
                     self.execution, self.session, self.schedule)
        self.assertEqual(self.vendor_article.category, "economy")
        self.assertEqual(self.synthetic_article.category, "other")
        self.assertEqual(self.empty_article.category, "weather")  # not in the map: kept, and reported
        self.assertEqual(self.new_article.category, "politics")
        self.assertEqual(self.execution.config, {"news_categories": ["economy"], "country": "ng"})
        self.assertEqual(self.session.config, {"news_categories": ["politics", "economy"], "country": "ng"})
        self.assertEqual(self.schedule.config,
                         {"news_categories": ["economy", "other", "weather"], "country": "ng"})
        self.assertRegex(out, r"news_articles\.category\s+2 changed; 1 row\(s\) with values not in the map")
        self.assertRegex(out, r"flow_schedules\.config\s+1 changed; 1 row\(s\) with values not in the map")

    def test_the_built_in_category_map_is_used_without_a_file(self):
        self.scrub(apply=True, only=["categories"], categories_file="")
        self.vendor_article.refresh_from_db()
        self.assertEqual(self.vendor_article.category, "economy")

    # idempotence, batching, audit

    def test_a_second_apply_finds_nothing(self):
        self.scrub(apply=True)
        after = self.snapshot()
        out = self.scrub(apply=True)
        self.assertEqual(self.snapshot(), after)
        self.assertIn("Done: 0 value(s) changed", out)
        self.assertIn("Dry run: 0 value(s) would change", self.scrub())

    def test_small_batches_cover_every_row(self):
        for index in range(5):
            self.article(f"b{index}", "business", {"article_id": f"b{index}"})
            ListeningSession.objects.create(name=f"b{index}", flow_type="autonomous", error_message=KEY_ERROR)
        messages = []
        scrub = HistoryScrub(terms=parse_terms(TERMS), model_map=parse_model_map(MODELS), batch_size=2, apply=True,
                             progress=messages.append)
        with mock.patch.object(history, "PROGRESS_EVERY", 2):
            result = history.run_scrub(scrub)
        counts = result.counts()
        self.assertEqual(counts["payloads"]["news_articles.raw_data"], 7)
        self.assertEqual(counts["errors"]["listening_sessions.error_message"], 7)
        self.assertEqual(counts["categories"]["news_articles.category"], 7)
        self.assertFalse(NewsArticle.objects.filter(category="business").exists())
        self.assertFalse(ListeningSession.objects.filter(error_message=KEY_ERROR).exists())
        self.assertTrue(any("batches of 2" in m for m in messages))

    def test_apply_records_a_started_and_a_final_audit_event_with_counts_and_no_terms(self):
        self.scrub(apply=True, requested_by="ops@example.org")
        started = AuditEvent.objects.get(action=AUDIT_STARTED_ACTION)
        event = AuditEvent.objects.get(action=AUDIT_ACTION)
        for recorded in (started, event):
            self.assertEqual(recorded.outcome, AuditEvent.Outcome.SUCCESS)
            self.assertEqual(recorded.actor_email, "ops@example.org")
            self.assertEqual(recorded.target_type, "integration_history")
            self.assertEqual(recorded.details["terms"], 4)
            self.assertEqual(recorded.details["batch_size"], 1000)
            self.assertEqual(recorded.details["categories_map"], "file")
            for word in SECRET_WORDS:
                self.assertNotIn(word, json.dumps(recorded.details).lower())
        self.assertNotIn("counts", started.details)
        self.assertLessEqual(started.occurred_at, event.occurred_at)
        self.assertEqual(event.details["started_event"], str(started.pk))
        self.assertEqual(event.details["counts"]["errors"]["flow_executions.error_message"], 1)
        self.assertEqual(event.details["counts"]["payloads"]["social_posts.raw_data"], 1)

    def test_the_started_event_is_recorded_before_the_first_write(self):
        # So a run killed outright (SIGTERM, SIGKILL), with no exception to record, still leaves it.
        seen = []
        real_run = HistoryScrub.run

        def run(scrub):
            seen.append(list(AuditEvent.objects.filter(action__startswith=AUDIT_ACTION).values_list("action",
                                                                                                  flat=True)))
            return real_run(scrub)

        with mock.patch.object(HistoryScrub, "run", run):
            self.scrub(apply=True)
        self.assertEqual(seen, [[AUDIT_STARTED_ACTION]])
        self.assertTrue(AuditEvent.objects.filter(action=AUDIT_ACTION).exists())

    def test_a_failure_is_audited_and_raised(self):
        with mock.patch.object(HistoryScrub, "_payloads", side_effect=RuntimeError("disk full")):
            with self.assertRaises(RuntimeError):
                self.scrub(apply=True)
        event = AuditEvent.objects.get(action=AUDIT_ACTION)
        self.assertEqual(event.outcome, AuditEvent.Outcome.FAILURE)
        self.assertEqual(event.actor_email, "(command)")
        self.assertEqual(event.details["error"], "RuntimeError")
        self.assertEqual(event.details["counts"]["errors"]["flow_executions.error_message"], 1)  # done before it
        self.assertEqual(event.details["started_event"], str(AuditEvent.objects.get(action=AUDIT_STARTED_ACTION).pk))

    def test_an_interrupted_apply_is_audited_and_raised(self):
        # Ctrl-C (KeyboardInterrupt is no Exception) after the errors were written, during the payloads.
        with mock.patch.object(HistoryScrub, "_payloads", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.scrub(apply=True, requested_by="ops@example.org")
        self.execution.refresh_from_db()
        self.assertEqual(self.execution.error_message, KEY_ERROR_AFTER)  # written before the interruption
        started = AuditEvent.objects.get(action=AUDIT_STARTED_ACTION)
        event = AuditEvent.objects.get(action=AUDIT_ACTION)
        self.assertEqual(event.outcome, AuditEvent.Outcome.FAILURE)
        self.assertEqual(event.actor_email, "ops@example.org")
        self.assertEqual(event.details["error"], "KeyboardInterrupt")
        self.assertEqual(event.details["started_event"], str(started.pk))
        self.assertEqual(event.details["counts"]["errors"]["flow_executions.error_message"], 1)
        self.assertEqual(event.details["counts"]["errors"]["listening_sessions.error_message"], 2)

    def test_a_batch_rolled_back_is_not_counted(self):
        # The second batch of listening sessions is written, then fails: its transaction is rolled back.
        real_save = HistoryScrub._save
        saves = []

        def save(scrub, model, rows, fields):
            real_save(scrub, model, rows, fields)
            if model is ListeningSession and rows:
                saves.append(rows)
                if len(saves) == 2:
                    raise DatabaseError("canceling statement due to statement timeout")

        scrub = HistoryScrub(terms=parse_terms(TERMS), kinds=["errors"], batch_size=1, apply=True)
        with mock.patch.object(HistoryScrub, "_save", save):
            with self.assertRaises(DatabaseError):
                history.run_scrub(scrub)
        rewritten = ListeningSession.objects.filter(error_message__in=[KEY_ERROR_AFTER, API_ERROR_AFTER]).count()
        self.assertEqual(rewritten, 1)
        self.assertEqual(ListeningSession.objects.filter(error_message__in=[KEY_ERROR, API_ERROR]).count(), 1)
        event = AuditEvent.objects.get(action=AUDIT_ACTION)
        self.assertEqual(event.outcome, AuditEvent.Outcome.FAILURE)
        self.assertEqual(event.details["counts"]["errors"]["listening_sessions.error_message"], rewritten)
        self.assertEqual(event.details["counts"]["errors"]["flow_executions.error_message"], 1)
        column = next(c for c in scrub.result.columns if c.label == "listening_sessions.error_message")
        self.assertEqual([pk for pk, _ in column.samples], [str(saves[0][0].pk)])

    def test_apply_refuses_to_start_when_no_audit_event_can_be_written(self):
        before = self.snapshot()
        with mock.patch.object(AuditEvent.objects, "exists", side_effect=DatabaseError("no such table")):
            with self.assertRaises(CommandError) as raised:
                self.scrub(apply=True)
        self.assertIn("audit trail cannot be written", str(raised.exception))
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(AuditEvent.objects.filter(action__startswith=AUDIT_ACTION).exists())
        with mock.patch.object(AuditEvent.objects, "exists", side_effect=DatabaseError("no such table")):
            self.assertIn("Dry run", self.scrub())  # a dry run writes nothing, so it needs no audit trail

    def test_apply_refuses_to_start_when_its_started_event_cannot_be_recorded(self):
        before = self.snapshot()
        with mock.patch("audit.services.record", return_value=None):
            with self.assertRaises(CommandError) as raised:
                self.scrub(apply=True)
        self.assertIn("audit trail cannot be written", str(raised.exception))
        self.assertIn("nothing was changed", str(raised.exception))
        self.assertEqual(self.snapshot(), before)

    def test_an_audit_event_that_could_not_be_recorded_is_an_error(self):
        out, err = io.StringIO(), io.StringIO()
        real_record = audit_services.record

        def record(action, **kwargs):  # the started event is written, the final one is not
            return real_record(action, **kwargs) if action == AUDIT_STARTED_ACTION else None

        with mock.patch("audit.services.record", record):
            with self.assertRaises(CommandError) as raised:
                call_command("scrub_integration_history", stdout=out, stderr=err, apply=True, **self.files)
        self.assertIn("audit event could not be recorded", str(raised.exception))
        self.assertNotIn("audit event recorded", out.getvalue())
        self.assertIn("could NOT be recorded", err.getvalue())
        self.execution.refresh_from_db()
        self.assertEqual(self.execution.error_message, KEY_ERROR_AFTER)  # the changes themselves were written

    # options

    def test_only_limits_the_kinds(self):
        before = self.snapshot()
        out = self.scrub(apply=True, only=["payloads"])
        self.assertNotIn("errors", out)
        self.refresh(self.execution, self.vendor_article)
        self.assertEqual(self.execution.error_message, KEY_ERROR)
        self.assertEqual(self.vendor_article.category, "business")
        self.assertEqual(self.vendor_article.raw_data, {"service": "beesoft-social-api", "legacy": True})
        self.assertNotEqual(self.snapshot(), before)

    def test_terms_can_come_from_stdin(self):
        self.scrub(apply=True, only=["errors"], terms_file="-", stdin=io.StringIO(TERMS))
        self.execution.refresh_from_db()
        self.assertEqual(self.execution.error_message, KEY_ERROR_AFTER)

    def test_without_terms_or_models_those_kinds_are_skipped(self):
        out = self.scrub(apply=True, terms_file="", models_file="")
        self.assertIn("errors: skipped (no --terms-file given)", out)
        self.assertIn("provenance: skipped (no --models-file given)", out)
        self.refresh(self.execution, self.old_provenance, self.vendor_post)
        self.assertEqual(self.execution.error_message, KEY_ERROR)
        self.assertIn("provider", self.old_provenance.raw_result["ai"])
        self.assertEqual(self.vendor_post.raw_data, {"service": "beesoft-social-api", "legacy": True})

    def test_unusable_input_files_stop_the_command_before_any_change(self):
        (self.tmp / "bad-terms.txt").write_text("service\n", encoding="utf-8")
        (self.tmp / "bad-models.json").write_text('{"acme-model-2": "Bad Alias"}', encoding="utf-8")
        (self.tmp / "bad.json").write_text("{not json", encoding="utf-8")
        before = self.snapshot()
        for options in ({"terms_file": str(self.tmp / "bad-terms.txt")},
                        {"terms_file": str(self.tmp / "missing.txt")},
                        {"models_file": str(self.tmp / "bad-models.json")},
                        {"models_file": "-"},
                        {"categories_file": str(self.tmp / "bad.json")},
                        {"batch_size": 0}):
            with self.assertRaises(CommandError, msg=options) as raised:
                self.scrub(apply=True, **options)
            self.assertNotIn("acme", str(raised.exception))
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(AuditEvent.objects.filter(action__startswith=AUDIT_ACTION).exists())

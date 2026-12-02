"""
The BeeSoft Social API contract examples (integrations/tests/contract/, copied from the service's docs/examples): the
copy is complete and current, and every answer in it is read by the client and services without loss.

When the service's repository is checked out next to this one (or BEESOFT_SOCIAL_API_REPO points at it), the copy is
compared with the service's own files; refresh it with
    cp <service repo>/docs/examples/*.json integrations/tests/contract/
"""
import json
import os
import unittest
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, override_settings

from integrations.ai.analysis import AIAnalysisService
from integrations.client import ERROR_CODES
from integrations.services import NewsService, ScrapingService, SocialService
from integrations.testing import CONTRACT_DIR, contract_example, fake_social_api, sent_json

SERVICE_REPO = Path(os.environ.get("BEESOFT_SOCIAL_API_REPO")
                    or Path(settings.BASE_DIR).resolve().parent.parent / "beesoft_social_api")
SERVICE_EXAMPLES = SERVICE_REPO / "docs" / "examples"


def files(folder: Path) -> dict:
    return {p.name: p.read_bytes() for p in sorted(folder.glob("*.json"))}


class CopyTests(SimpleTestCase):
    @unittest.skipUnless(SERVICE_EXAMPLES.is_dir(), "the service's repository is not checked out next to this one")
    def test_the_copy_equals_the_service_examples(self):
        ours, theirs = files(CONTRACT_DIR), files(SERVICE_EXAMPLES)
        self.assertEqual(sorted(ours), sorted(theirs))
        self.assertEqual([name for name in ours if ours[name] != theirs[name]], [])

    def test_the_index_lists_every_example(self):
        index = contract_example("index.json")
        self.assertEqual(set(index), set(files(CONTRACT_DIR)) - {"index.json"})

    def test_examples_are_json_objects(self):
        for name in files(CONTRACT_DIR):
            with self.subTest(name):
                self.assertIsInstance(contract_example(name), dict)

    def test_the_errors_cover_every_code_sentinel_maps(self):
        index = contract_example("index.json")
        self.assertEqual({meta["code"] for meta in index.values() if meta["kind"] == "error"}, set(ERROR_CODES))


@override_settings(SENTINEL_AI_MODEL="", SENTINEL_AI_DISCOVERY_MODEL="", SENTINEL_AI_SENTIMENT_MODEL="",
                   SENTINEL_AI_NARRATIVE_MODEL="")
class AnswerTests(SimpleTestCase):
    """Each 200 example, answered to the call that requests it, is read without loss."""

    def client_for(self, name):
        sent = []

        def handler(request):
            sent.append(request)
            return contract_example(name)
        return fake_social_api(handler), sent

    def test_every_answer_example_is_read(self):
        index = contract_example("index.json")
        answers = sorted(name for name, meta in index.items() if meta["kind"] == "response")
        read = {}
        for name in answers:
            client, sent = self.client_for(name)
            path = index[name]["path"]
            if path == "/v1/news/latest":
                read[name] = len(NewsService(client).fetch_latest())
            elif path == "/v1/news/search":
                read[name] = len(NewsService(client).fetch_by_query("q"))
            elif path == "/v1/social/search":
                read[name] = len(SocialService(client).search_twitter("q"))
            elif path == "/v1/scraping/profile":
                read[name] = int(bool(ScrapingService(client).scrape_profile("twitter", "u").username))
            elif path == "/v1/scraping/thread":
                read[name] = len(ScrapingService(client).scrape_thread("twitter", "https://x.com/u/status/1").replies)
            elif path == "/v1/ai/generate":
                read[name] = len(AIAnalysisService(client).analyze_sentiment(
                    [{"content": "a", "platform": "twitter"}, {"content": "b", "platform": "twitter"}]))
            elif path == "/v1/status":
                read[name] = len(client.status()["capabilities"])
            else:  # /healthz and /v1/ai/models: not called by Sentinel's code; still read by the client
                read[name] = int(bool(client.get(path, capability="status").data))
            self.assertEqual([r.url.path for r in sent], [path], name)
        self.assertEqual(read, {
            "ai-generate.response.json": 2, "ai-models.response.json": 1, "healthz.response.json": 1,
            "news-latest.response.json": 1, "news-search.response.json": 1, "scraping-profile.response.json": 1,
            "scraping-thread.response.json": 2, "social-search.response.json": 2, "status.response.json": 4,
        })

    def test_requests_use_only_the_example_keys(self):
        """What Sentinel sends uses the keys of the contract's request examples (the service rejects any other)."""
        cases = {
            "news-latest.request.json": lambda c: NewsService(c).fetch_latest(category="politics", keywords=["k"]),
            "news-search.request.json": lambda c: NewsService(c).fetch_by_query("q", country="ng"),
            "social-search.request.json": lambda c: SocialService(c).search_twitter("q"),
            "scraping-profile.request.json": lambda c: ScrapingService(c).scrape_profile("twitter", "u"),
            "scraping-thread.request.json": lambda c: ScrapingService(c).scrape_thread("twitter", "https://x.com/a/1"),
            "ai-generate.request.json": lambda c: AIAnalysisService(c, model="bsa-ai-1").analyze_narrative([]),
        }
        answers = {
            "news-latest.request.json": "news-latest.response.json",
            "news-search.request.json": "news-search.response.json",
            "social-search.request.json": "social-search.response.json",
            "scraping-profile.request.json": "scraping-profile.response.json",
            "scraping-thread.request.json": "scraping-thread.response.json",
        }
        index = contract_example("index.json")
        self.assertEqual(set(cases), {name for name, meta in index.items() if meta["kind"] == "request"})
        for name, call in cases.items():
            with self.subTest(name):
                answer = contract_example(answers[name]) if name in answers else {
                    "task": "narrative", "output": {}, "model": {"alias": "bsa-ai-1", "build": "3f9a1c2b7d4e"},
                    "usage": {"upstream_ms": 1, "attempts": 1}}
                sent = []
                call(fake_social_api(lambda request: sent.append(request) or answer))
                allowed = set(contract_example(name)) | ({"model"} if name.startswith("ai-") else set())
                self.assertLessEqual(set(sent_json(sent[0])), allowed)
                self.assertEqual(sent[0].url.path, index[name]["path"])
                json.dumps(sent_json(sent[0]))  # plain JSON

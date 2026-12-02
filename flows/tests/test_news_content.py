"""
Articles without content (the news service gives null when a source has none): the steps use the description instead
and never fail on the missing text.
"""
from unittest import mock

from django.test import TestCase

from analysis.models import AnalysisResult
from core.enums import AnalysisType
from flows.engine.base import FlowContext
from flows.tasks import narrative_analysis, news_ingestion, signal_discovery
from integrations.testing import contract_example, fake_social_api, sent_json
from listening.models import ListeningSession, NewsArticle

DESCRIPTION = "Lawmakers approved the revised appropriation bill on Monday after a twelve-hour session."


class FakeService:
    """Answers news requests with the contract example (content null) and AI requests with an empty result."""

    def __init__(self):
        self.bodies = []

    def __call__(self, request):
        body = sent_json(request)
        self.bodies.append((request.url.path, body))
        if request.url.path.startswith("/v1/news/"):
            return contract_example("news-latest.response.json")
        output = {"keywords": ["budget"], "hashtags": [], "topics": [], "keyword_scores": []} \
            if body["task"] == "discovery" else {"dominant_narratives": [], "themes": [], "entities": [], "summary": ""}
        return {"task": body["task"], "output": output, "model": {"alias": "bsa-ai-1", "build": "3f9a1c2b7d4e"},
                "usage": {}, "schema_adjustments": []}

    def prompts(self):
        return [body["prompt"] for path, body in self.bodies if path == "/v1/ai/generate"]


class NullContentTests(TestCase):
    def setUp(self):
        self.session = ListeningSession.objects.create(name="s", flow_type="autonomous")
        self.fake = FakeService()

    def context(self, **kwargs):
        return FlowContext(flow_execution_id="f", listening_session_id=str(self.session.id), **kwargs)

    def run_step(self, step, context):
        with mock.patch("integrations.client.get_client", return_value=fake_social_api(self.fake)):
            return step.execute_step(context)

    def test_news_ingestion_passes_empty_text_not_null(self):
        self.assertIsNone(contract_example("news-latest.response.json")["items"][0]["content"])
        context = self.run_step(news_ingestion, self.context(config={"news_categories": ["politics"],
                                                                     "country": "NG"}))
        self.assertEqual(self.fake.bodies, [("/v1/news/latest", {"country": "ng", "category": "politics",
                                                                 "limit": 10})])  # one provider page
        self.assertEqual(context.news_articles[0]["content"], "")
        self.assertEqual(context.news_articles[0]["description"], DESCRIPTION)
        self.assertEqual(NewsArticle.objects.get().content, "")

    def test_signal_discovery_uses_the_description(self):
        context = self.context(news_articles=[{"title": "Senate passes budget", "description": DESCRIPTION,
                                               "content": None}])
        self.run_step(signal_discovery, context)
        self.assertEqual(context.errors, [])
        self.assertIn(DESCRIPTION, self.fake.prompts()[0])
        self.assertTrue(AnalysisResult.objects.filter(analysis_type=AnalysisType.SIGNAL_DISCOVERY.value,
                                                      discovered_keywords=["budget"]).exists())

    def test_narrative_analysis_uses_the_description(self):
        context = self.context(news_articles=[{"title": None, "description": DESCRIPTION, "content": None}],
                               social_posts=[{"platform": "twitter", "content": None}])
        self.run_step(narrative_analysis, context)
        self.assertEqual(context.errors, [])
        self.assertIn(DESCRIPTION, self.fake.prompts()[0])
        self.assertTrue(AnalysisResult.objects.filter(analysis_type=AnalysisType.NARRATIVE.value).exists())

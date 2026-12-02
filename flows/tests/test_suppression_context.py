"""Suppressed authors' posts are neither stored nor passed to the later steps (and so never reach the AI service)."""
from unittest import mock

from django.test import TestCase

from flows.engine.base import FlowContext
from flows.tasks import social_listening
from integrations.testing import contract_example, fake_social_api, sent_json
from listening.models import AuthorSuppression, ListeningSession, SocialPost


class SuppressionContextTests(TestCase):
    def test_suppressed_author_is_left_out_of_the_context(self):
        # The social search answer of the service's contract: two posts, by example_commuter and example_watch.
        answer = contract_example("social-search.response.json")
        session = ListeningSession.objects.create(name="s", flow_type="directed")
        AuthorSuppression.objects.create(platform="twitter", handle=AuthorSuppression.normalise("@Example_Commuter"),
                                         reason="DSR-1")
        requests = []

        def handler(request):
            requests.append(sent_json(request))
            return answer

        context = FlowContext(flow_execution_id="f", listening_session_id=str(session.id),
                              config={"keywords": ["fuel"], "platforms": ["twitter"]})
        with mock.patch("integrations.client.get_client", return_value=fake_social_api(handler)):
            social_listening.execute_step(context)
        self.assertEqual(requests, [{"platform": "twitter", "query": "fuel", "sort": "relevance", "pages": 1}])
        self.assertEqual(list(SocialPost.objects.values_list("author_username", flat=True)), ["example_watch"])
        self.assertEqual([p["author_username"] for p in context.social_posts], ["example_watch"])
        self.assertEqual(context.errors, [])

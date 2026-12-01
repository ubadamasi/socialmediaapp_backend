"""Suppressed authors' posts are neither stored nor passed to the later steps (and so never reach the AI provider)."""
from types import SimpleNamespace
from unittest import mock

from django.test import TestCase

from flows.engine.base import FlowContext
from flows.tasks import social_listening
from listening.models import AuthorSuppression, ListeningSession, SocialPost


class SuppressionContextTests(TestCase):
    def test_suppressed_author_is_left_out_of_the_context(self):
        session = ListeningSession.objects.create(name="s", flow_type="directed")
        AuthorSuppression.objects.create(platform="twitter", handle=AuthorSuppression.normalise("@Objector"),
                                         reason="DSR-1")
        from django.utils import timezone
        posts = [SimpleNamespace(post_id=pid, platform="twitter", content=f"text {pid}", author_id="",
                                 author_username=handle, author_display_name="", published_at=timezone.now(),
                                 post_url=f"https://x.com/{pid}", engagement=None, hashtags=[], mentions=[],
                                 raw_data={}, signal_id=None)
                 for pid, handle in (("1", "objector"), ("2", "someone_else"))]
        context = FlowContext(flow_execution_id="f", listening_session_id=str(session.id),
                              config={"keywords": ["fuel"], "platforms": ["twitter"]})
        provider = mock.Mock()
        provider.search_twitter.return_value = posts
        provider.search_instagram.return_value = []
        with mock.patch.object(social_listening, "ProviderRegistry") as registry:
            registry.return_value.get_social_provider.return_value = provider
            social_listening.execute_step(context)
        self.assertEqual(list(SocialPost.objects.values_list("author_username", flat=True)), ["someone_else"])
        self.assertEqual([p["author_username"] for p in context.social_posts], ["someone_else"])

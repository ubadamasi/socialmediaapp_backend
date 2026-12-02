"""News, social and scraping services: the requests they send and how the contract's answers become Sentinel's data."""
import datetime as dt
from unittest import mock

from django.test import SimpleTestCase, override_settings
from django.utils import timezone

from integrations import ProviderRegistry
from integrations.ai.analysis import AIAnalysisService
from integrations.base.news import NewsArticleData
from integrations.base.social import SocialPostData
from integrations.exceptions import APIResponseError, CapabilityDisabledError, IntegrationError, \
    ServiceConfigurationError
from integrations.services import NewsService, ScrapingService, SocialService
from integrations.services.news import LEGACY_CATEGORIES, MAX_ARTICLES_PER_REQUEST, NEWS_CATEGORIES, \
    normalise_category
from integrations.testing import contract_example, error_response, fake_social_api, sent_json


class Fake:
    """A fake service answering every request with `answer`, recording the requests."""

    def __init__(self, answer):
        self.answer, self.requests = answer, []
        self.client = fake_social_api(self.handle)

    def handle(self, request):
        self.requests.append(request)
        return self.answer(request) if callable(self.answer) else self.answer

    @property
    def body(self):
        return sent_json(self.requests[-1])


class NewsTests(SimpleTestCase):
    def test_latest_request_and_mapping(self):
        fake = Fake(contract_example("news-latest.response.json"))
        articles = NewsService(fake.client).fetch_latest(country="NG", category="politics",
                                                         keywords=["budget", " senate "], page_size=10)
        self.assertEqual(fake.requests[0].url.path, "/v1/news/latest")
        self.assertEqual(fake.body, contract_example("news-latest.request.json"))
        [article] = articles
        [item] = contract_example("news-latest.response.json")["items"]
        self.assertIsInstance(article, NewsArticleData)
        for field in ("article_id", "title", "description", "source_name", "source_url", "category", "keywords",
                      "image_url", "language", "country"):
            self.assertEqual(getattr(article, field), item[field], field)
        self.assertIsNone(item["content"])
        self.assertEqual(article.content, "")  # null becomes ""
        self.assertEqual(article.published_at.isoformat().replace("+00:00", "Z"), item["published_at"])
        self.assertTrue(timezone.is_aware(article.published_at))
        self.assertEqual(article.raw_data, {"service": "beesoft-social-api",
                                            "request_id": fake.requests[0].headers["X-Request-ID"]})
        article.title = "mutable"  # the dataclasses stay mutable

    def test_search_request_and_mapping(self):
        fake = Fake(contract_example("news-search.response.json"))
        request = contract_example("news-search.request.json")
        [article] = NewsService(fake.client).fetch_by_query(request["query"], page_size=request["limit"],
                                                            country=request["country"].upper())
        [item] = contract_example("news-search.response.json")["items"]
        self.assertEqual(fake.requests[0].url.path, "/v1/news/search")
        self.assertEqual(fake.body, request)
        self.assertEqual((article.category, article.content), (item["category"], item["content"]))
        self.assertEqual(article.image_url, item["image_url"] or "")

    def test_absent_keys_are_left_out(self):
        fake = Fake({"items": [], "count": 0})
        news = NewsService(fake.client)
        news.fetch_latest()
        self.assertEqual(fake.body, {"country": "ng", "limit": 10})
        news.fetch_by_query("fuel")
        self.assertEqual(fake.body, {"query": "fuel", "limit": 10})  # no country filter, no dates
        news.fetch_latest(country="", category="", keywords=["", "  "])
        self.assertEqual(fake.body, {"country": "ng", "limit": 10})

    def test_limits_are_clamped_to_one_provider_page(self):
        # At most 10 articles a request, as before the move: the service bills each page of 10 it fetches.
        self.assertEqual(MAX_ARTICLES_PER_REQUEST, 10)
        fake = Fake({"items": [], "count": 0})
        news = NewsService(fake.client)
        for page_size, limit in ((0, 1), (-3, 1), (500, 10), (100, 10), (50, 10), (11, 10), (10, 10), (7, 7),
                                 (None, 10), ("abc", 10)):
            with self.subTest(page_size=page_size):
                news.fetch_latest(page_size=page_size)
                self.assertEqual(fake.body["limit"], limit)
                news.fetch_by_query("fuel", page_size=page_size)
                self.assertEqual(fake.body["limit"], limit)

    def test_keywords_and_query_stay_within_the_contract(self):
        fake = Fake({"items": [], "count": 0})
        news = NewsService(fake.client)
        words = [f"word{i}" for i in range(12)]
        news.fetch_latest(keywords=["word0", *words])  # duplicates removed, then the first 10 sent
        self.assertEqual(fake.body["keywords"], words[:10])
        news.fetch_latest(keywords=["k" * 100])
        self.assertEqual(fake.body["keywords"], ["k" * 100])
        with self.assertRaises(APIResponseError):
            news.fetch_latest(keywords=["fuel", "k" * 101])
        news.fetch_by_query("q" * 512)
        with self.assertRaises(APIResponseError):
            news.fetch_by_query("q" * 513)
        self.assertEqual(len(fake.requests), 3)  # nothing sent for the refused ones

    def test_country_is_normalised(self):
        fake = Fake({"items": [], "count": 0})
        news = NewsService(fake.client)
        for country, sent in (("NG", "ng"), (" gh ", "gh"), ("", "ng"), (None, "ng")):
            news.fetch_latest(country=country)
            self.assertEqual(fake.body["country"], sent)
        for bad in ("Nigeria", "ng,gh", "n1"):
            with self.assertRaises(APIResponseError):
                news.fetch_latest(country=bad)
        self.assertEqual(len(fake.requests), 4)  # nothing sent for a bad country

    def test_legacy_categories_are_mapped(self):
        fake = Fake({"items": [], "count": 0})
        news = NewsService(fake.client)
        for legacy, neutral in (("business", "economy"), ("Crime", "security"), ("top", "other"),
                                ("health", "social"), ("science", "technology"), ("POLITICS", "politics")):
            news.fetch_latest(category=legacy)
            self.assertEqual(fake.body["category"], neutral)
        with self.assertRaises(APIResponseError):
            news.fetch_latest(category="gossip")
        self.assertTrue(set(LEGACY_CATEGORIES.values()) <= set(NEWS_CATEGORIES))
        self.assertEqual({normalise_category(c) for c in NEWS_CATEGORIES}, set(NEWS_CATEGORIES))

    def test_the_search_takes_no_dates(self):
        fake = Fake({"items": [], "count": 0})
        with self.assertRaises(IntegrationError):
            NewsService(fake.client).fetch_by_query("fuel", from_date=dt.datetime(2026, 1, 1))
        with self.assertRaises(IntegrationError):
            NewsService(fake.client).fetch_by_query("   ")
        self.assertEqual(fake.requests, [])

    def test_unusable_items(self):
        answer = {"count": 4, "retrieved_at": "2026-11-30T09:15:02Z", "items": [
            {"article_id": "", "source_url": "https://a.test/1", "published_at": "2026-11-30T07:00:00Z"},
            {"article_id": "x" * 256, "source_url": "https://a.test/2", "published_at": "2026-11-30T07:00:00Z"},
            {"article_id": "ok", "source_url": "https://a.test/" + "p" * 2000, "published_at": "not a time",
             "title": None, "source_name": None, "description": None, "content": None, "category": None,
             "image_url": None, "keywords": None, "language": None, "country": None},
            "not an object",
        ]}
        [article] = NewsService(Fake(answer).client).fetch_latest()
        self.assertEqual(article.article_id, "ok")
        self.assertEqual((article.title, article.source_name, article.description, article.content), ("",) * 4)
        self.assertEqual((article.source_url, article.image_url, article.category, article.keywords),
                         ("", "", "", []))
        self.assertEqual((article.language, article.country), ("en", "ng"))
        self.assertEqual(article.published_at, dt.datetime(2026, 11, 30, 9, 15, 2, tzinfo=dt.timezone.utc))

    def test_a_naive_time_is_utc(self):
        answer = {"count": 1, "items": [{"article_id": "a", "source_url": "https://a.test/",
                                         "published_at": "2026-11-30T07:00:00"}]}
        [article] = NewsService(Fake(answer).client).fetch_latest()
        self.assertEqual(article.published_at, dt.datetime(2026, 11, 30, 7, tzinfo=dt.timezone.utc))

    def test_an_unreadable_answer(self):
        with self.assertRaises(APIResponseError):
            NewsService(Fake({"items": {"not": "a list"}}).client).fetch_latest()


class SocialTests(SimpleTestCase):
    def test_request_and_mapping(self):
        example = contract_example("social-search.response.json")
        request = contract_example("social-search.request.json")
        fake = Fake(example)
        posts = SocialService(fake.client).search_twitter(request["query"], sort_by=request["sort"],
                                                          page=request["pages"], page_size=50)
        self.assertEqual(fake.requests[0].url.path, "/v1/social/search")
        self.assertEqual(fake.body, request)  # no limit: page_size is ignored
        self.assertEqual(len(posts), len(example["items"]))
        for post, item in zip(posts, example["items"]):
            self.assertIsInstance(post, SocialPostData)
            for field in ("post_id", "post_url", "platform", "author_username", "content", "hashtags", "mentions",
                          "media_urls", "language", "is_repost"):
                self.assertEqual(getattr(post, field), item[field], field)
            self.assertEqual(post.author_id, item["author_id"] or "")  # null becomes ""
            self.assertEqual(post.author_display_name, item["author_display_name"] or "")
            self.assertEqual(post.engagement.to_dict(), item["engagement"])
            self.assertEqual(post.published_at.isoformat().replace("+00:00", "Z"), item["published_at"])
            self.assertTrue(timezone.is_aware(post.published_at))
        first = posts[0]
        self.assertIsNone(example["items"][0]["author_id"])
        self.assertEqual(first.raw_data["service"], "beesoft-social-api")
        first.signal_id = "signal-1"  # the flow step tags posts with their signal
        self.assertEqual(first.signal_id, "signal-1")

    def test_instagram_pages_and_sort(self):
        fake = Fake({"items": [], "count": 0})
        social = SocialService(fake.client)
        social.search_instagram("#Lagos", page=0)
        self.assertEqual(fake.body, {"platform": "instagram", "query": "#Lagos", "sort": "relevance", "pages": 1})
        social.search_twitter("x", sort_by="Popular", page=99)
        self.assertEqual((fake.body["sort"], fake.body["pages"]), ("popular", 10))
        social.search_twitter("x", sort_by="newest", page="3")
        self.assertEqual((fake.body["sort"], fake.body["pages"]), ("recent", 3))
        with self.assertRaises(IntegrationError):
            social.search_twitter("  ")
        self.assertEqual(len(fake.requests), 3)

    def test_search_all_platforms(self):
        fake = Fake(contract_example("social-search.response.json"))
        self.assertEqual(len(SocialService(fake.client).search_all_platforms("fuel")), 4)
        self.assertEqual([sent_json(r)["platform"] for r in fake.requests], ["twitter", "instagram"])


class ScrapingTests(SimpleTestCase):
    def test_profile(self):
        request = contract_example("scraping-profile.request.json")
        item = contract_example("scraping-profile.response.json")["profile"]
        fake = Fake(contract_example("scraping-profile.response.json"))
        profile = ScrapingService(fake.client).scrape_profile(request["platform"], request["username"])
        self.assertEqual(fake.requests[0].url.path, "/v1/scraping/profile")
        self.assertEqual(fake.body, request)
        for field in ("platform", "username", "display_name", "user_id", "bio", "profile_url", "avatar_url",
                      "follower_count", "following_count", "post_count", "is_verified", "is_private", "location",
                      "website"):
            self.assertEqual(getattr(profile, field), item[field], field)
        self.assertEqual(profile.joined_date.isoformat().replace("+00:00", "Z"), item["joined_date"])
        self.assertEqual(profile.raw_data["service"], "beesoft-social-api")

    def test_thread(self):
        request = contract_example("scraping-thread.request.json")
        item = contract_example("scraping-thread.response.json")["thread"]
        fake = Fake(contract_example("scraping-thread.response.json"))
        thread = ScrapingService(fake.client).scrape_thread(request["platform"], request["post_url"],
                                                            max_replies=request["max_replies"])
        self.assertEqual(fake.requests[0].url.path, "/v1/scraping/thread")
        self.assertEqual(fake.body, request)
        self.assertEqual(thread.thread_id, item["thread_id"])
        self.assertIsNone(item["root_post"]["comments"])
        self.assertEqual(thread.root_post, {k: v for k, v in item["root_post"].items() if v is not None})
        self.assertNotIn("comments", thread.root_post)  # null keys are dropped
        self.assertEqual([r.to_dict() | {"published_at": r.published_at.isoformat().replace("+00:00", "Z")}
                          for r in thread.replies], item["replies"])
        self.assertEqual((thread.total_replies, thread.participants), (item["total_replies"], item["participants"]))

    def test_max_replies_is_clamped_and_platform_checked(self):
        fake = Fake(contract_example("scraping-thread.response.json"))
        scraping = ScrapingService(fake.client)
        scraping.scrape_thread("Twitter", "https://x.com/a/status/1", max_replies=1000)
        self.assertEqual((fake.body["platform"], fake.body["max_replies"]), ("twitter", 200))
        with self.assertRaises(IntegrationError):
            scraping.scrape_profile("tiktok", "someone")
        self.assertEqual(len(fake.requests), 1)

    def test_switched_off(self):
        fake = Fake(lambda request: error_response("capability_disabled", 403, request, reason="switched_off"))
        with self.assertRaises(CapabilityDisabledError) as caught:
            ScrapingService(fake.client).scrape_profile("twitter", "someone")
        self.assertIn("scraping is not enabled", str(caught.exception))


class RegistryTests(SimpleTestCase):
    def test_services_are_bound_to_the_process_client(self):
        client = fake_social_api(lambda request: {})
        with mock.patch("integrations.client.get_client", return_value=client):
            registry = ProviderRegistry()
            services = [registry.get_news_provider(), registry.get_social_provider(), registry.get_ai_provider(),
                        registry.get_scraping_provider()]
            another_ai = ProviderRegistry.get_ai_provider()
        self.assertEqual([type(s) for s in services], [NewsService, SocialService, AIAnalysisService, ScrapingService])
        self.assertTrue(all(s.client is client for s in services))
        self.assertIsNot(another_ai, services[2])  # one AI service per step: it records which model answered

    @override_settings(BEESOFT_SOCIAL_API_URL="", BEESOFT_SOCIAL_API_KEY="")
    def test_unconfigured(self):
        for getter in (ProviderRegistry.get_news_provider, ProviderRegistry.get_social_provider,
                       ProviderRegistry.get_ai_provider, ProviderRegistry.get_scraping_provider):
            with self.assertRaises(ServiceConfigurationError):
                getter()

    def test_health_check_reads_the_status(self):
        status = contract_example("status.response.json")
        client = fake_social_api(lambda request: status)
        self.assertTrue(NewsService(client).health_check())
        self.assertFalse(ScrapingService(client).health_check())  # disabled
        status["capabilities"]["ai"]["status"] = "unknown"  # no call since the service started: not a fault
        self.assertTrue(AIAnalysisService(client).health_check())
        status["capabilities"]["social"]["status"] = "degraded"
        self.assertFalse(SocialService(client).health_check())
        down = fake_social_api(lambda request: error_response("upstream_unavailable", 503, request))
        self.assertFalse(NewsService(down).health_check())

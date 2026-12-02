"""
News settings of a flow use the news service's vocabulary: the eight neutral categories and a lower-case two-letter
country. Values saved by earlier versions ("business", "NG") are still accepted and mapped.
"""
from datetime import time
from unittest import mock

from django.test import SimpleTestCase, TestCase

from flows.models import FlowSchedule
from flows.serializers import FlowInitiationSerializer, FlowScheduleSerializer
from flows.services import normalise_news_settings
from flows.tasks_runner import run_scheduled_flow


def initiation(**fields):
    return FlowInitiationSerializer(data={"name": "n", "flow_type": "autonomous", **fields})


class FlowInitiationNewsSettingsTests(SimpleTestCase):
    def test_neutral_categories_are_accepted(self):
        serializer = initiation(news_categories=["politics", "economy", "security", "social", "technology",
                                                 "sports", "entertainment", "other"])
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_legacy_categories_are_mapped_and_deduplicated(self):
        serializer = initiation(news_categories=["Business", "economy", "crime", "top", "science", "health"])
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["news_categories"],
                         ["economy", "security", "other", "technology", "social"])

    def test_unknown_categories_are_refused(self):
        serializer = initiation(news_categories=["politics", "gossip"])
        self.assertFalse(serializer.is_valid())
        self.assertIn("news_categories", serializer.errors)

    def test_country_is_lower_cased_and_defaults_to_ng(self):
        for given, expected in (("NG", "ng"), (" gh ", "gh"), ("", "ng"), (None, "ng")):
            serializer = initiation(news_keywords=["budget"], country=given)
            self.assertTrue(serializer.is_valid(), serializer.errors)
            self.assertEqual(serializer.validated_data["country"], expected, given)
        serializer = initiation(news_keywords=["budget"])
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["country"], "ng")

    def test_a_country_that_is_not_a_two_letter_code_is_refused(self):
        for given in ("nga", "Nigeria", "n1"):
            serializer = initiation(news_keywords=["budget"], country=given)
            self.assertFalse(serializer.is_valid(), given)
            self.assertIn("country", serializer.errors)


class FlowScheduleNewsSettingsTests(SimpleTestCase):
    def schedule(self, config):
        return FlowScheduleSerializer(data={"name": "n", "flow_type": "autonomous", "frequency": "daily",
                                            "time_of_day": "06:00", "config": config})

    def test_config_is_normalised(self):
        serializer = self.schedule({"news_categories": ["business", "politics", "economy"], "country": "NG"})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["config"],
                         {"news_categories": ["economy", "politics"], "country": "ng"})

    def test_unknown_values_are_refused(self):
        for config in ({"news_categories": ["gossip"]}, {"news_keywords": ["budget"], "country": "Nigeria"}):
            serializer = self.schedule(config)
            self.assertFalse(serializer.is_valid(), config)
            self.assertIn("config", serializer.errors)

    def test_stored_configs_are_normalised_when_a_schedule_fires(self):
        stored = {"news_categories": ["business", "crime", "gossip"], "country": "NG", "keywords": ["fuel"]}
        self.assertEqual(normalise_news_settings(stored),
                         {"news_categories": ["economy", "security", "gossip"], "country": "ng",
                          "keywords": ["fuel"]})
        self.assertEqual(stored["country"], "NG")  # a copy: the stored schedule is not changed here
        self.assertEqual(normalise_news_settings({"keywords": ["fuel"]}), {"keywords": ["fuel"]})
        self.assertEqual(normalise_news_settings({"country": ""})["country"], "ng")


class ScheduledFireTests(TestCase):
    """A schedule saved by an earlier version fires with its news settings in the current vocabulary."""

    def test_a_legacy_schedule_fires_with_normalised_news_settings(self):
        stored = {"news_categories": ["business", "crime", "economy"], "country": "NG", "news_keywords": ["fuel"]}
        schedule = FlowSchedule.objects.create(name="daily", flow_type="autonomous", frequency="daily",
                                               time_of_day=time(6, 0), config=stored)
        with mock.patch("flows.services.initiate_flow_execution") as initiate:
            initiate.return_value.id = "execution-1"
            result = run_scheduled_flow(str(schedule.id))
        self.assertEqual(result["status"], "queued")
        initiate.assert_called_once()
        self.assertEqual(initiate.call_args.kwargs["config"],
                         {"news_categories": ["economy", "security"], "country": "ng", "news_keywords": ["fuel"]})
        self.assertEqual(initiate.call_args.kwargs["schedule"], schedule)
        schedule.refresh_from_db()
        self.assertEqual(schedule.config, stored)  # the stored schedule itself is left as it was


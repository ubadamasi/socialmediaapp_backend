"""Shared test helpers."""
from django.core.cache import cache
from django.test import TestCase


class ThrottleFreeTestCase(TestCase):
    """
    The sign-in and two-step endpoints are rate-limited (10 requests a minute per client), and DRF keeps the counters
    in the cache, which outlives a single test: each test here starts with none, so its result does not depend on
    which tests ran before it in the same minute.
    """

    def setUp(self):
        super().setUp()
        cache.clear()

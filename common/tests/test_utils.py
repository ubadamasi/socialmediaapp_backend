"""Tests for common utility functions."""
from datetime import datetime
from django.test import TestCase

from common.utils import (
    generate_hash,
    safe_json_loads,
    truncate_string,
    normalize_keywords,
    parse_datetime,
    chunk_list,
    merge_dicts,
)


class GenerateHashTests(TestCase):
    """Tests for generate_hash function."""

    def test_generates_consistent_hash(self):
        """Same input produces same hash."""
        content = "test content"
        hash1 = generate_hash(content)
        hash2 = generate_hash(content)
        self.assertEqual(hash1, hash2)

    def test_different_content_different_hash(self):
        """Different input produces different hash."""
        hash1 = generate_hash("content1")
        hash2 = generate_hash("content2")
        self.assertNotEqual(hash1, hash2)

    def test_returns_64_char_hex_string(self):
        """SHA-256 produces 64 character hex string."""
        result = generate_hash("test")
        self.assertEqual(len(result), 64)
        self.assertTrue(all(c in '0123456789abcdef' for c in result))


class SafeJsonLoadsTests(TestCase):
    """Tests for safe_json_loads function."""

    def test_parses_valid_json(self):
        """Successfully parses valid JSON."""
        result = safe_json_loads('{"key": "value"}')
        self.assertEqual(result, {"key": "value"})

    def test_returns_default_on_invalid_json(self):
        """Returns default value for invalid JSON."""
        result = safe_json_loads("not json", default={})
        self.assertEqual(result, {})

    def test_returns_none_by_default(self):
        """Returns None by default when parsing fails."""
        result = safe_json_loads("invalid")
        self.assertIsNone(result)


class TruncateStringTests(TestCase):
    """Tests for truncate_string function."""

    def test_returns_short_string_unchanged(self):
        """Short strings are not modified."""
        result = truncate_string("short", max_length=10)
        self.assertEqual(result, "short")

    def test_truncates_long_string(self):
        """Long strings are truncated with suffix."""
        result = truncate_string("this is a very long string", max_length=10)
        self.assertEqual(result, "this is...")
        self.assertEqual(len(result), 10)

    def test_handles_empty_string(self):
        """Empty string returns empty."""
        result = truncate_string("")
        self.assertEqual(result, "")

    def test_handles_none(self):
        """None input returns None."""
        result = truncate_string(None)
        self.assertIsNone(result)


class NormalizeKeywordsTests(TestCase):
    """Tests for normalize_keywords function."""

    def test_lowercases_keywords(self):
        """Keywords are converted to lowercase."""
        result = normalize_keywords(["Hello", "WORLD"])
        self.assertEqual(result, ["hello", "world"])

    def test_removes_duplicates(self):
        """Duplicate keywords are removed."""
        result = normalize_keywords(["test", "TEST", "Test"])
        self.assertEqual(result, ["test"])

    def test_strips_whitespace(self):
        """Whitespace is stripped from keywords."""
        result = normalize_keywords(["  hello  ", "\tworld\n"])
        self.assertEqual(result, ["hello", "world"])

    def test_removes_empty_strings(self):
        """Empty strings are removed."""
        result = normalize_keywords(["hello", "", "  ", "world"])
        self.assertEqual(result, ["hello", "world"])

    def test_returns_sorted_list(self):
        """Results are sorted alphabetically."""
        result = normalize_keywords(["zebra", "apple", "mango"])
        self.assertEqual(result, ["apple", "mango", "zebra"])


class ParseDatetimeTests(TestCase):
    """Tests for parse_datetime function."""

    def test_parses_iso_format(self):
        """Parses ISO 8601 format."""
        result = parse_datetime("2024-01-15T10:30:00Z")
        self.assertIsNotNone(result)
        self.assertEqual(result.year, 2024)
        self.assertEqual(result.month, 1)
        self.assertEqual(result.day, 15)

    def test_parses_date_only(self):
        """Parses date-only format."""
        result = parse_datetime("2024-01-15")
        self.assertIsNotNone(result)
        self.assertEqual(result.date(), datetime(2024, 1, 15).date())

    def test_returns_none_for_invalid(self):
        """Returns None for invalid datetime strings."""
        result = parse_datetime("not a date")
        self.assertIsNone(result)

    def test_handles_empty_string(self):
        """Empty string returns None."""
        result = parse_datetime("")
        self.assertIsNone(result)


class ChunkListTests(TestCase):
    """Tests for chunk_list function."""

    def test_chunks_evenly_divisible(self):
        """List evenly divisible by chunk size."""
        result = chunk_list([1, 2, 3, 4, 5, 6], 2)
        self.assertEqual(result, [[1, 2], [3, 4], [5, 6]])

    def test_chunks_with_remainder(self):
        """Last chunk contains remainder."""
        result = chunk_list([1, 2, 3, 4, 5], 2)
        self.assertEqual(result, [[1, 2], [3, 4], [5]])

    def test_empty_list(self):
        """Empty list returns empty list."""
        result = chunk_list([], 3)
        self.assertEqual(result, [])


class MergeDictsTests(TestCase):
    """Tests for merge_dicts function."""

    def test_merges_flat_dicts(self):
        """Merges flat dictionaries."""
        base = {"a": 1, "b": 2}
        override = {"b": 3, "c": 4}
        result = merge_dicts(base, override)
        self.assertEqual(result, {"a": 1, "b": 3, "c": 4})

    def test_merges_nested_dicts(self):
        """Recursively merges nested dictionaries."""
        base = {"a": {"b": 1, "c": 2}}
        override = {"a": {"c": 3, "d": 4}}
        result = merge_dicts(base, override)
        self.assertEqual(result, {"a": {"b": 1, "c": 3, "d": 4}})

    def test_does_not_modify_original(self):
        """Original dictionaries are not modified."""
        base = {"a": 1}
        override = {"b": 2}
        merge_dicts(base, override)
        self.assertEqual(base, {"a": 1})
        self.assertEqual(override, {"b": 2})

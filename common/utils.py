"""
Utility functions for Project Sentinel.

Shared helper functions used across the application.
"""
import hashlib
import json
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID


def generate_hash(content: str) -> str:
    """
    Generate a SHA-256 hash of the given content.

    Args:
        content: String content to hash.

    Returns:
        Hexadecimal hash string.
    """
    return hashlib.sha256(content.encode('utf-8')).hexdigest()


def safe_json_loads(data: str, default: Any = None) -> Any:
    """
    Safely parse JSON string, returning default on failure.

    Args:
        data: JSON string to parse.
        default: Value to return if parsing fails.

    Returns:
        Parsed JSON data or default value.
    """
    try:
        return json.loads(data)
    except (json.JSONDecodeError, TypeError):
        return default


def truncate_string(text: str, max_length: int = 255, suffix: str = "...") -> str:
    """
    Truncate a string to the specified maximum length.

    Args:
        text: String to truncate.
        max_length: Maximum length including suffix.
        suffix: String to append when truncating.

    Returns:
        Truncated string with suffix if needed.
    """
    if not text or len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def normalize_keywords(keywords: List[str]) -> List[str]:
    """
    Normalize a list of keywords for consistent processing.

    - Lowercase all keywords
    - Remove duplicates
    - Strip whitespace
    - Remove empty strings

    Args:
        keywords: List of keyword strings.

    Returns:
        Normalized list of unique keywords.
    """
    normalized = set()
    for keyword in keywords:
        if keyword:
            cleaned = keyword.strip().lower()
            if cleaned:
                normalized.add(cleaned)
    return sorted(normalized)


def parse_datetime(value: str, formats: Optional[List[str]] = None) -> Optional[datetime]:
    """
    Parse datetime string using multiple format patterns.

    Args:
        value: Datetime string to parse.
        formats: List of format patterns to try.

    Returns:
        Parsed datetime or None if parsing fails.
    """
    if not value:
        return None

    default_formats = [
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
    ]
    formats = formats or default_formats

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


def uuid_to_str(value: UUID) -> str:
    """
    Convert UUID to string representation.

    Args:
        value: UUID object.

    Returns:
        String representation of UUID.
    """
    return str(value) if value else ""


def chunk_list(items: List[Any], chunk_size: int) -> List[List[Any]]:
    """
    Split a list into chunks of specified size.

    Args:
        items: List to split.
        chunk_size: Size of each chunk.

    Returns:
        List of chunks.
    """
    return [items[i:i + chunk_size] for i in range(0, len(items), chunk_size)]


def merge_dicts(base: Dict, override: Dict) -> Dict:
    """
    Deep merge two dictionaries.

    Override values take precedence. Nested dicts are merged recursively.

    Args:
        base: Base dictionary.
        override: Dictionary with override values.

    Returns:
        Merged dictionary.
    """
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value
    return result

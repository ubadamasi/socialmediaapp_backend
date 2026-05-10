"""
Keyword and regex matching helpers for KeywordWatchlist.

Patterns are compiled once per process and cached by their string
representation, since watchlists are read-mostly. Substring matching is
case-insensitive.
"""
import re
from functools import lru_cache


@lru_cache(maxsize=512)
def _compile(pattern: str) -> re.Pattern | None:
    """
    Compile a regex pattern with case-insensitive flag.

    Returns None for invalid patterns rather than raising — admin-supplied
    input should fail open (rule is ignored) instead of crashing the
    ingestion path. Validation should happen at watchlist save time.
    """
    try:
        return re.compile(pattern, re.IGNORECASE)
    except re.error:
        return None


def find_matches(
    text: str,
    keywords: list[str],
    regex_patterns: list[str],
) -> list[str]:
    """
    Return all keyword substrings and regex patterns that hit `text`.

    Substrings match case-insensitively. Regex patterns match with
    `re.search` (anywhere in the text) and are reported by the original
    pattern string so callers can log the rule that fired.
    """
    if not text:
        return []

    hits: list[str] = []
    lowered = text.lower()

    for kw in keywords or []:
        if not kw:
            continue
        if kw.lower() in lowered:
            hits.append(kw)

    for pat in regex_patterns or []:
        if not pat:
            continue
        compiled = _compile(pat)
        if compiled and compiled.search(text):
            hits.append(pat)

    return hits


def validate_regex(pattern: str) -> bool:
    """Return True if `pattern` compiles as a regex; for use in serializers."""
    try:
        re.compile(pattern)
        return True
    except re.error:
        return False

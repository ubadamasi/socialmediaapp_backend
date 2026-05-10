"""
Severity computation for content flags.

A flag's severity is a single 0-100 score combining the flag-type
weight, AI confidence (or watchlist baseline), engagement reach, and
co-occurrence with other flags on the same post. The score maps to four
discrete bands (LOW/MEDIUM/HIGH/CRITICAL) consumed by the email policy.
"""
from core.enums import FlagSource, FlagType


# Base weights per AI flag type. Tuned so that high-confidence calls
# land in the upper-MEDIUM / HIGH / CRITICAL bands respectively without
# any bumps. Keyword flags use the watchlist's own `base_severity` and
# bypass the confidence multiplier.
BASE_WEIGHTS: dict[str, int] = {
    FlagType.INCITEMENT.value: 80,
    FlagType.HATE_SPEECH.value: 65,
    FlagType.HARASSMENT.value: 55,
}

# Email is suppressed below this threshold (MEDIUM band lower bound).
EMAIL_THRESHOLD: int = 40


def compute_severity(
    *,
    flag_type: str,
    source: str,
    ai_confidence: float = 1.0,
    watchlist_base: int | None = None,
    post_engagement: int = 0,
    co_occurring_count: int = 0,
) -> int:
    """
    Compute a 0-100 severity score for a content flag.

    Formula:
        AI flags     -> base × (0.5 + 0.5 × confidence)
        Keyword flags -> watchlist_base (or 50 fallback)

        + min(20, post_engagement // 100)   -- engagement bump (1 point per 100 engagements, capped)
        + min(15, co_occurring_count × 5)   -- co-occurrence bump (other flag types on the same post)
        capped at 100.

    Caller is responsible for passing accurate engagement and
    co_occurring_count; both default to zero so single-flag, low-engagement
    posts produce the unmodified base.
    """
    if source == FlagSource.KEYWORD.value:
        base = watchlist_base if watchlist_base is not None else 50
        score = float(base)
    else:
        base = BASE_WEIGHTS.get(flag_type, 50)
        score = base * (0.5 + 0.5 * float(ai_confidence))

    score += min(20, post_engagement // 100)
    score += min(15, co_occurring_count * 5)

    return min(100, int(score))

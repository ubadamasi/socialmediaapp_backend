"""
AI analysis through the BeeSoft Social API: signal discovery, sentiment and narrative analysis.

Sentinel keeps the prompts (prompts.py), the response schemas (schemas.py) and the clean-up of the answers. The service
runs one structured generation per request (POST /v1/ai/generate) and reports which model answered: an immutable alias
and a build fingerprint, stored with every result (integrations.base.ai.model_info).

Model choice, first match wins: the model given to this service (evaluate_ai --model), SENTINEL_AI_<TASK>_MODEL,
SENTINEL_AI_MODEL; with none set no model is sent and the service uses this deployment's default for the task.

Data minimisation (NDPA 2023): requests carry only the post text and platform, never the author or Sentinel's ids.
"""
import logging
import re
import unicodedata
from typing import List, Optional

from django.conf import settings

from integrations import client as social_api
from integrations.base.ai import (
    AIAnalysisProviderInterface,
    AspectSentiment,
    EntityData,
    NarrativeResult,
    SentimentResult,
    SignalDiscoveryResult,
    ThemeData,
    TopicData,
)
from integrations.client import SERVICE_ID, SERVICE_NAME
from integrations.exceptions import APIResponseError, IntegrationError, ServiceConfigurationError
from .prompts import NARRATIVE_PROMPT, SENTIMENT_PROMPT, SIGNAL_DISCOVERY_PROMPT
from .schemas import DISCOVERY_RESPONSE_SCHEMA, NARRATIVE_RESPONSE_SCHEMA, SENTIMENT_RESPONSE_SCHEMA

logger = logging.getLogger("sentinel.integrations.ai")

TASKS = ("discovery", "sentiment", "narrative")
# A model alias as the service accepts it (e.g. "bsa-ai-1").
_ALIAS_RE = re.compile(r"[a-z][a-z0-9-]{1,31}")
# A model identity as the service reports it, kept with results.
_IDENTITY_RE = re.compile(r"[A-Za-z0-9._@+-]{1,64}")
# A leading attribution line that post text from older searches began with ("@<handle> on X|Twitter|Instagram",
# "<handle> on Instagram"), followed by a blank line or nothing. The service no longer sends it; this is a safety net
# so a handle never reaches a prompt. Matched after NFKC folding, so "𝕏" reads as "X". Only those platform names
# follow "on", so a post that opens "@SomeAgency on Monday" keeps its first line.
_ATTRIBUTION_LINE_RE = re.compile(r"@[\w.]{1,64}\s+on\s+(?:x|twitter|instagram)|[\w.]{1,64}\s+on\s+instagram",
                                  re.IGNORECASE)
_LEADING_BLANK_LINES_RE = re.compile(r"\A(?:[ \t]*\r?\n)+")


def _alias(value: str, source: str) -> str:
    alias = str(value).strip()
    if not _ALIAS_RE.fullmatch(alias):
        raise ServiceConfigurationError(f"{source} is not a model alias of the {SERVICE_NAME} (e.g. bsa-ai-1)")
    return alias


def _without_attribution_line(content: str) -> str:
    """The post text without a leading "@<handle> on X|Twitter|Instagram" / "<handle> on Instagram" line."""
    first, _, rest = content.partition("\n")
    if not _ATTRIBUTION_LINE_RE.fullmatch(unicodedata.normalize("NFKC", first).strip()):
        return content
    if rest.split("\n", 1)[0].strip():
        return content  # text right on the next line: a post's own first line, not the attribution shape
    return _LEADING_BLANK_LINES_RE.sub("", rest)


class AIAnalysisService(AIAnalysisProviderInterface):
    """
    AIAnalysisProviderInterface over the BeeSoft Social API.

    One instance per flow step (ProviderRegistry.get_ai_provider() builds a new one): it records which model identity
    answered each task, for provenance(task).
    """

    capability = "ai"
    SENTIMENT_BATCH = 10  # posts per request

    def __init__(self, client: "social_api.SocialApiClient", model: Optional[str] = None):
        """model: an alias for every task (evaluate_ai --model); None follows the settings (see model_for)."""
        super().__init__(client)
        self.model = _alias(model, "The requested model") if model else None
        self._answered: List[tuple] = []  # (task, alias, build) of every answer, in call order

    @classmethod
    def from_settings(cls, model: Optional[str] = None) -> "AIAnalysisService":
        return cls(social_api.get_client(), model=model)

    def model_for(self, task: str) -> Optional[str]:
        """
        The alias to request for a task: this service's model, else SENTINEL_AI_<TASK>_MODEL, else SENTINEL_AI_MODEL;
        None (no model sent) lets the service use this deployment's default for the task.
        """
        if self.model:
            return self.model
        for name in (f"SENTINEL_AI_{task.upper()}_MODEL", "SENTINEL_AI_MODEL"):
            value = str(getattr(settings, name, "") or "").strip()
            if value:
                return _alias(value, name)
        return None

    # ------------------------------------------------------------------ #
    # Provenance
    # ------------------------------------------------------------------ #

    def provenance(self, task: str) -> dict:
        """
        What model_info stores for a task: {"service", "task", "model", "build"} of the last answer, plus
        "models": [{"model", "build"}, ...] when more than one identity answered. "model" is None when no call
        succeeded.
        """
        served = [(alias, build) for name, alias, build in self._answered if name == task]
        model, build = served[-1] if served else (None, None)
        info = {"service": SERVICE_ID, "task": task, "model": model, "build": build}
        identities = list(dict.fromkeys(served))
        if len(identities) > 1:
            info["models"] = [{"model": m, "build": b} for m, b in identities]
        return info

    def served_models(self, task: Optional[str] = None) -> List[dict]:
        """The identities that answered ({"model", "build"}), in first-use order: for one task, or for all."""
        served = [(alias, build) for name, alias, build in self._answered if task is None or name == task]
        return [{"model": m, "build": b} for m, b in dict.fromkeys(served)]

    # ------------------------------------------------------------------ #
    # Generation
    # ------------------------------------------------------------------ #

    def _generate(self, task: str, prompt: str, response_schema: dict):
        """One structured generation; records the identity that answered and returns the model's JSON output."""
        body = {"task": task, "prompt": prompt, "response_schema": response_schema}
        model = self.model_for(task)
        if model:
            body["model"] = model
        result = self.client.post("/v1/ai/generate", body, capability=self.capability)
        identity = result.data.get("model")
        alias = identity.get("alias") if isinstance(identity, dict) else None
        if not isinstance(alias, str) or not _IDENTITY_RE.fullmatch(alias):
            raise APIResponseError(
                f"{SERVICE_NAME} AI response did not name the model (request {result.request_id})",
                capability=self.capability, code="bad_response", detail="model.alias missing or unreadable",
                request_id=result.request_id,
            )
        build = identity.get("build")
        build = build if isinstance(build, str) and _IDENTITY_RE.fullmatch(build) else None
        self._answered.append((task, alias, build))
        return result.data.get("output")

    @staticmethod
    def _object(output, task: str) -> dict:
        if not isinstance(output, dict):
            raise APIResponseError(f"{SERVICE_NAME} AI answer has an unexpected shape ({task})", capability="ai",
                                   code="bad_response", detail="output is not an object")
        return output

    @staticmethod
    def _unreadable(what: str, error: Exception) -> IntegrationError:
        """A neutral error for an answer Sentinel could not turn into a result (the model's text is not echoed)."""
        logger.error("%s failed: the AI answer could not be read (%s)", what, type(error).__name__)
        return IntegrationError(f"{what} failed: the AI answer could not be read ({type(error).__name__})",
                                provider="ai", original_error=error)

    # A usable search term. Hashtags: one word of 2-40 Latin letters (accented ones too: Yoruba, Igbo, Hausa), digits
    # or underscores after an optional "#". Keywords: at most 60 characters and 8 words. Anything else is a malformed
    # generation (a repetition loop such as "#LagosRailRailRail...", or stray tokens in another script such as
    # "#FuelPriceHike荣耀", seen from one model) and would become a junk signal and a wasted social search.
    _HASHTAG_RE = re.compile(r"#?[0-9A-Za-z_\u00C0-\u024F\u1E00-\u1EFF\u0300-\u036F]{2,40}")
    _KEYWORD_MAX_CHARS, _KEYWORD_MAX_WORDS = 60, 8

    @classmethod
    def _one_term_per_entry(cls, values, hashtags: bool = False) -> List[str]:
        """
        One search term per list entry, de-duplicated (case-insensitively), in order, malformed terms dropped. Models
        may return several terms in one string despite the list schema (seen: ["#a;#b;#c"]), which would otherwise
        become one unsearchable signal. Hashtags never contain spaces, so they are also split on whitespace and
        commas; keywords ("Lagos Blue Line") only on semicolons and line breaks.
        """
        pattern = r"[;,\s]+" if hashtags else r"[;\n]+"
        seen, terms, dropped = set(), [], 0
        for value in values or []:
            parts = [part.strip() for part in re.split(pattern, str(value)) if part.strip()]
            for term in parts:
                if term.lower() in seen:
                    continue
                if hashtags:
                    # In an entry holding several tokens ("#ASUUStrike KanoProtests in the requested format"), plain
                    # lowercase words are prose, not hashtags: keep tokens with a "#", a capital letter or a digit.
                    looks_like_tag = term.startswith("#") or any(ch.isupper() or ch.isdigit() for ch in term)
                    usable = cls._HASHTAG_RE.fullmatch(term) is not None and (len(parts) == 1 or looks_like_tag)
                else:
                    usable = len(term) <= cls._KEYWORD_MAX_CHARS and len(term.split()) <= cls._KEYWORD_MAX_WORDS
                if not usable:
                    dropped += 1
                    continue
                seen.add(term.lower())
                terms.append(term)
        if dropped:
            logger.warning(
                "Dropped %d malformed %s from the model's answer", dropped, "hashtag(s)" if hashtags else "keyword(s)"
            )
        return terms

    def discover_signals(
        self,
        articles: List[dict],
        max_keywords: int = 20,
        max_hashtags: int = 10,
    ) -> SignalDiscoveryResult:
        """Extract signals (keywords, hashtags, topics) from news articles."""
        try:
            # Format articles for the prompt
            articles_text = self._format_articles(articles)

            prompt = SIGNAL_DISCOVERY_PROMPT.format(
                articles=articles_text,
                max_keywords=max_keywords,
                max_hashtags=max_hashtags,
            )

            logger.info(f"Discovering signals from {len(articles)} articles")

            result_data = self._object(self._generate("discovery", prompt, DISCOVERY_RESPONSE_SCHEMA), "discovery")

            topics = [
                TopicData(
                    name=t.get("name", ""),
                    relevance_score=t.get("relevance_score", 0.5),
                    related_keywords=t.get("related_keywords", []),
                )
                for t in result_data.get("topics", [])
            ]

            # Convert keyword_scores list to confidence_scores dict
            keyword_scores = result_data.get("keyword_scores", [])
            confidence_scores = {
                ks.get("keyword", ""): ks.get("score", 0.5)
                for ks in keyword_scores
                if ks.get("keyword")
            }

            return SignalDiscoveryResult(
                keywords=self._one_term_per_entry(result_data.get("keywords"))[:max_keywords],
                hashtags=self._one_term_per_entry(result_data.get("hashtags"), hashtags=True)[:max_hashtags],
                topics=topics,
                confidence_scores=confidence_scores,
            )

        except IntegrationError:
            raise
        except Exception as e:
            raise self._unreadable("Signal discovery", e)

    def analyze_sentiment(
        self,
        posts: List[dict],
        include_aspects: bool = True,
    ) -> List[SentimentResult]:
        """Analyze sentiment of social media posts, in requests of SENTIMENT_BATCH posts."""
        try:
            results = []

            # Process in batches to avoid token limits
            batch_size = self.SENTIMENT_BATCH
            for i in range(0, len(posts), batch_size):
                batch = posts[i:i + batch_size]
                posts_text = self._format_posts(batch)

                prompt = SENTIMENT_PROMPT.format(posts=posts_text)

                logger.info(f"Analyzing sentiment for batch {i // batch_size + 1}")

                answers = self._generate("sentiment", prompt, SENTIMENT_RESPONSE_SCHEMA)
                batch_results = self._match_to_posts(answers, len(batch))

                for position, result_data in batch_results:
                    aspects = []
                    if include_aspects:
                        aspects = [
                            AspectSentiment(
                                aspect=a.get("aspect", ""),
                                sentiment=a.get("sentiment", "neutral"),
                                confidence=a.get("confidence", 0.5),
                            )
                            for a in result_data.get("aspects", [])
                        ]

                    emotions_raw = result_data.get("emotions") or {}
                    emotions = {
                        "anger": float(emotions_raw.get("anger", 0.0)),
                        "joy": float(emotions_raw.get("joy", 0.0)),
                        "sadness": float(emotions_raw.get("sadness", 0.0)),
                        "surprise": float(emotions_raw.get("surprise", 0.0)),
                    }

                    flags_raw = result_data.get("flags") or {}
                    flags = {
                        "hate_speech": float(flags_raw.get("hate_speech", 0.0)),
                        "harassment": float(flags_raw.get("harassment", 0.0)),
                        "incitement": float(flags_raw.get("incitement", 0.0)),
                    }

                    results.append(SentimentResult(
                        sentiment=result_data.get("sentiment", "neutral"),
                        confidence=result_data.get("confidence", 0.5),
                        summary=result_data.get("summary", ""),
                        aspects=aspects,
                        emotions=emotions,
                        flags=flags,
                        post_index=i + position,
                    ))

            return results

        except IntegrationError:
            raise
        except Exception as e:
            raise self._unreadable("Sentiment analysis", e)

    def analyze_narrative(
        self,
        posts: List[dict],
        context: Optional[str] = None,
    ) -> NarrativeResult:
        """Identify narratives and themes across posts."""
        try:
            posts_text = self._format_posts(posts)

            prompt = NARRATIVE_PROMPT.format(
                posts=posts_text,
                context=context or "No additional context provided.",
            )

            logger.info(f"Analyzing narratives from {len(posts)} posts")

            result_data = self._object(self._generate("narrative", prompt, NARRATIVE_RESPONSE_SCHEMA), "narrative")

            themes = [
                ThemeData(
                    theme=t.get("theme", ""),
                    prevalence=t.get("prevalence", 0.5),
                    supporting_evidence=t.get("supporting_evidence", []),
                )
                for t in result_data.get("themes", [])
            ]

            entities = [
                EntityData(
                    name=e.get("name", ""),
                    entity_type=e.get("type", "unknown"),
                    mentions=e.get("mentions", 1),
                    sentiment=e.get("sentiment"),
                )
                for e in result_data.get("entities", [])
            ]

            return NarrativeResult(
                dominant_narratives=result_data.get("dominant_narratives", []),
                themes=themes,
                entities=entities,
                summary=result_data.get("summary", ""),
            )

        except IntegrationError:
            raise
        except Exception as e:
            raise self._unreadable("Narrative analysis", e)

    @staticmethod
    def _match_to_posts(answers, batch_size: int) -> List[tuple]:
        """
        (position in the batch, answer) for each post the model answered for, in post order. Answers are matched by
        their post_number ("Post 1" is position 0); an answer with a missing, out-of-range or repeated number is
        dropped, so a skipped or merged post never shifts the others onto the wrong post. Without any post numbers
        (an older answer shape), answers are positional only when there is exactly one per post.
        """
        answers = [a for a in (answers if isinstance(answers, list) else []) if isinstance(a, dict)]
        numbered = {}
        for answer in answers:
            number = answer.get("post_number")
            if isinstance(number, int) and not isinstance(number, bool) and 1 <= number <= batch_size \
                    and number not in numbered:
                numbered[number] = answer
        if not numbered and len(answers) == batch_size:
            matched = list(enumerate(answers))
        else:
            matched = [(number - 1, numbered[number]) for number in sorted(numbered)]
        if len(matched) != batch_size or len(answers) != batch_size:
            logger.warning(
                "Sentiment answer covered %d of %d posts (%d answers); unmatched posts have no result",
                len(matched), batch_size, len(answers),
            )
        return matched

    def _format_articles(self, articles: List[dict]) -> str:
        """Format articles for prompt: title, and the content (or the description when there is no content)."""
        formatted = []
        for i, article in enumerate(articles, 1):
            title = article.get("title") or ""
            content = article.get("content") or article.get("description") or ""
            # Truncate content to avoid token limits
            if len(content) > 500:
                content = content[:500] + "..."
            formatted.append(f"Article {i}:\nTitle: {title}\nContent: {content}\n")
        return "\n".join(formatted)

    def _format_posts(self, posts: List[dict]) -> str:
        """
        Format social posts for prompt: number, platform and text only. The author's handle is never sent (data
        minimisation, NDPA 2023): the analysis does not need to know who wrote a post. A leading attribution line
        ("@<handle> on X") in older post text is dropped for the same reason.
        """
        formatted = []
        for i, post in enumerate(posts, 1):
            content = _without_attribution_line(post.get("content") or "")
            platform = post.get("platform", "unknown")
            formatted.append(f"Post {i} (on {platform}):\n{content}\n")
        return "\n".join(formatted)

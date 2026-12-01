"""
Google Gemini provider implementation.

Provides AI-powered analysis using Google's Gemini API.
"""
import json
import logging
import re
import time
from typing import List, Optional, Callable, TypeVar

from django.conf import settings

from integrations.base.provider import ProviderConfig

T = TypeVar("T")
from integrations.base.ai import (
    AIAnalysisProviderInterface,
    SignalDiscoveryResult,
    SentimentResult,
    NarrativeResult,
    TopicData,
    AspectSentiment,
    ThemeData,
    EntityData,
)
from integrations.exceptions import IntegrationError, ProviderConfigurationError
from .prompts import SIGNAL_DISCOVERY_PROMPT, SENTIMENT_PROMPT, NARRATIVE_PROMPT
from .schemas import SignalDiscoverySchema, SentimentSchema, NarrativeSchema

logger = logging.getLogger("sentinel.integrations.gemini")


class GeminiProvider(AIAnalysisProviderInterface):
    """
    Google Gemini implementation of AIAnalysisProviderInterface.

    Uses google-genai SDK for API communication with structured output.
    """

    provider_name = "gemini"
    # The model when GEMINI_MODEL is empty; GEMINI_{DISCOVERY,SENTIMENT,NARRATIVE}_MODEL override it per task. Google
    # retires models: change a setting, not the code. Chosen 2026-11-22 with `manage.py evaluate_ai` (results in
    # compliance/evidence/ai-eval/): gemini-2.5-flash shuts down on 1 Dec 2026 (its requests then go to
    # gemini-3.5-flash-lite); gemini-3.5-flash-lite matched it on accuracy (98.8% vs 100% on 80 posts), discovery
    # (8/8 well-formed hashtags per topic) and price, at a quarter of the latency; gemini-3.6-flash was the most
    # consistent and least sensitive to group names in sentiment, but returned 1 hashtag of 8 with stray tokens, at
    # five times the price; gemini-2.5-flash-lite is closed to new users. Re-run the evaluation before any change.
    DEFAULT_MODEL_ID = "gemini-3.5-flash-lite"
    REQUEST_TIMEOUT_SECONDS = 120

    def __init__(self, config: ProviderConfig):
        """Initialize with configuration: config.extra["model"] picks the model, and config.extra["models"] (task →
        model: "discovery", "sentiment", "narrative") overrides it per task."""
        super().__init__(config)
        self.MODEL_ID = (config.extra or {}).get("model") or self.DEFAULT_MODEL_ID
        self.TASK_MODELS = {task: model for task, model in ((config.extra or {}).get("models") or {}).items() if model}
        self._client = None

    def model_for(self, task: str) -> str:
        """The model a task uses: its own setting if there is one, otherwise the provider's model."""
        return self.TASK_MODELS.get(task) or self.MODEL_ID

    def _validate_config(self) -> None:
        """Validate that API key is provided."""
        if not self.config.api_key:
            raise ProviderConfigurationError(
                "Gemini API key is required",
                provider=self.provider_name,
            )

    # A usable search term. Hashtags: one word of 2-40 Latin letters (accented ones too: Yoruba, Igbo, Hausa), digits
    # or underscores after an optional "#". Keywords: at most 60 characters and 8 words. Anything else is a malformed
    # generation (a repetition loop such as "#LagosRailRailRail...", or stray tokens in another script such as
    # "#FuelPriceHike荣耀" from gemini-3.6-flash) and would become a junk signal and a wasted social search.
    _HASHTAG_RE = re.compile(r"#?[0-9A-Za-z_\u00C0-\u024F\u1E00-\u1EFF\u0300-\u036F]{2,40}")
    _KEYWORD_MAX_CHARS, _KEYWORD_MAX_WORDS = 60, 8

    @classmethod
    def _one_term_per_entry(cls, values, hashtags: bool = False) -> List[str]:
        """
        One search term per list entry, de-duplicated (case-insensitively), in order, malformed terms dropped. Models
        may return several terms in one string despite the list schema (gemini-3.8-flash: ["#a;#b;#c"]), which would
        otherwise become one unsearchable signal. Hashtags never contain spaces, so they are also split on whitespace
        and commas; keywords ("Lagos Blue Line") only on semicolons and line breaks.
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

    def _get_client(self):
        """Lazy initialization of the Gemini client."""
        if self._client is None:
            try:
                from google import genai
                from google.genai import types
                # A bounded wait per request: a generation that loops (seen with gemini-3.8-flash) must fail the
                # call, which the flow steps handle, instead of holding a flow step for many minutes.
                self._client = genai.Client(
                    api_key=self.config.api_key,
                    http_options=types.HttpOptions(timeout=self.REQUEST_TIMEOUT_SECONDS * 1000),
                )
            except ImportError:
                raise IntegrationError(
                    "google-genai package is not installed",
                    provider=self.provider_name,
                )
        return self._client

    def _with_retry(
        self,
        operation: Callable[[], T],
        max_retries: int = 3,
        base_delay: float = 2.0,
        max_delay: float = 60.0,
    ) -> T:
        """
        Execute an operation with exponential backoff retry on rate limit errors.

        Args:
            operation: Callable to execute
            max_retries: Maximum number of retry attempts
            base_delay: Initial delay in seconds
            max_delay: Maximum delay cap in seconds

        Returns:
            Result of the operation

        Raises:
            IntegrationError: If all retries are exhausted
        """
        last_error = None

        for attempt in range(max_retries + 1):
            try:
                return operation()
            except Exception as e:
                error_str = str(e)
                # Check if it's a rate limit error (429 or RESOURCE_EXHAUSTED)
                is_rate_limit = "429" in error_str or "RESOURCE_EXHAUSTED" in error_str

                if not is_rate_limit or attempt == max_retries:
                    raise

                last_error = e
                # Exponential backoff: 2s, 4s, 8s, ... capped at max_delay
                delay = min(base_delay * (2 ** attempt), max_delay)
                logger.warning(
                    f"Rate limited (attempt {attempt + 1}/{max_retries + 1}), "
                    f"retrying in {delay:.1f}s..."
                )
                time.sleep(delay)

        # Should not reach here, but just in case
        raise IntegrationError(
            f"Max retries ({max_retries}) exceeded: {last_error}",
            provider=self.provider_name,
            original_error=last_error,
        )

    def health_check(self) -> bool:
        """Check API connectivity with minimal request."""
        try:
            client = self._get_client()
            response = client.models.generate_content(
                model=self.MODEL_ID,
                contents="Hello, respond with OK.",
            )
            return response is not None
        except Exception as e:
            logger.warning(f"Health check failed: {e}")
            return False

    @classmethod
    def from_settings(cls) -> "GeminiProvider":
        """Create provider from Django settings."""
        api_key = getattr(settings, "GEMINI_API_KEY", "")
        if not api_key:
            raise ProviderConfigurationError(
                "GEMINI_API_KEY not configured in settings",
                provider="gemini",
            )
        config = ProviderConfig(api_key=api_key, extra={
            "model": getattr(settings, "GEMINI_MODEL", ""),
            "models": {
                "discovery": getattr(settings, "GEMINI_DISCOVERY_MODEL", ""),
                "sentiment": getattr(settings, "GEMINI_SENTIMENT_MODEL", ""),
                "narrative": getattr(settings, "GEMINI_NARRATIVE_MODEL", ""),
            },
        })
        return cls(config)

    def discover_signals(
        self,
        articles: List[dict],
        max_keywords: int = 20,
        max_hashtags: int = 10,
    ) -> SignalDiscoveryResult:
        """Extract signals from news articles using Gemini."""
        try:
            client = self._get_client()
            from google.genai import types

            # Format articles for the prompt
            articles_text = self._format_articles(articles)

            prompt = SIGNAL_DISCOVERY_PROMPT.format(
                articles=articles_text,
                max_keywords=max_keywords,
                max_hashtags=max_hashtags,
            )

            logger.info(f"Discovering signals from {len(articles)} articles")

            def _call_api():
                return client.models.generate_content(
                    model=self.model_for("discovery"),
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=SignalDiscoverySchema,
                    ),
                )

            response = self._with_retry(_call_api)

            # Parse structured response
            result_data = json.loads(response.text)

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
            logger.error(f"Signal discovery failed: {e}")
            raise IntegrationError(
                f"Failed to discover signals: {str(e)}",
                provider=self.provider_name,
                original_error=e,
            )

    def analyze_sentiment(
        self,
        posts: List[dict],
        include_aspects: bool = True,
    ) -> List[SentimentResult]:
        """Analyze sentiment of social media posts."""
        try:
            client = self._get_client()
            from google.genai import types

            results = []

            # Process in batches to avoid token limits
            batch_size = 10
            for i in range(0, len(posts), batch_size):
                batch = posts[i:i + batch_size]
                posts_text = self._format_posts(batch)

                prompt = SENTIMENT_PROMPT.format(posts=posts_text)

                logger.info(f"Analyzing sentiment for batch {i // batch_size + 1}")

                def _call_api():
                    return client.models.generate_content(
                        model=self.model_for("sentiment"),
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=list[SentimentSchema],
                        ),
                    )

                response = self._with_retry(_call_api)

                batch_results = self._match_to_posts(json.loads(response.text), len(batch))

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
            logger.error(f"Sentiment analysis failed: {e}")
            raise IntegrationError(
                f"Failed to analyze sentiment: {str(e)}",
                provider=self.provider_name,
                original_error=e,
            )

    def analyze_narrative(
        self,
        posts: List[dict],
        context: Optional[str] = None,
    ) -> NarrativeResult:
        """Identify narratives and themes across posts."""
        try:
            client = self._get_client()
            from google.genai import types

            posts_text = self._format_posts(posts)

            prompt = NARRATIVE_PROMPT.format(
                posts=posts_text,
                context=context or "No additional context provided.",
            )

            logger.info(f"Analyzing narratives from {len(posts)} posts")

            def _call_api():
                return client.models.generate_content(
                    model=self.model_for("narrative"),
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=NarrativeSchema,
                    ),
                )

            response = self._with_retry(_call_api)

            result_data = json.loads(response.text)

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
            logger.error(f"Narrative analysis failed: {e}")
            raise IntegrationError(
                f"Failed to analyze narratives: {str(e)}",
                provider=self.provider_name,
                original_error=e,
            )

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
        """Format articles for prompt."""
        formatted = []
        for i, article in enumerate(articles, 1):
            title = article.get("title", "")
            content = article.get("content", "") or article.get("description", "")
            # Truncate content to avoid token limits
            if len(content) > 500:
                content = content[:500] + "..."
            formatted.append(f"Article {i}:\nTitle: {title}\nContent: {content}\n")
        return "\n".join(formatted)

    def _format_posts(self, posts: List[dict]) -> str:
        """
        Format social posts for prompt: number, platform and text only. The author's handle is never sent (data
        minimisation, NDPA 2023): the analysis does not need to know who wrote a post.
        """
        formatted = []
        for i, post in enumerate(posts, 1):
            content = post.get("content", "")
            platform = post.get("platform", "unknown")
            formatted.append(f"Post {i} (on {platform}):\n{content}\n")
        return "\n".join(formatted)

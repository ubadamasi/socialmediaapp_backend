"""
Google Gemini provider implementation.

Provides AI-powered analysis using Google's Gemini API.
"""
import json
import logging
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
    MODEL_ID = "gemini-2.0-flash"

    def __init__(self, config: ProviderConfig):
        """Initialize with configuration."""
        super().__init__(config)
        self._client = None

    def _validate_config(self) -> None:
        """Validate that API key is provided."""
        if not self.config.api_key:
            raise ProviderConfigurationError(
                "Gemini API key is required",
                provider=self.provider_name,
            )

    def _get_client(self):
        """Lazy initialization of the Gemini client."""
        if self._client is None:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.config.api_key)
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
        config = ProviderConfig(api_key=api_key)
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
                    model=self.MODEL_ID,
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
                keywords=result_data.get("keywords", [])[:max_keywords],
                hashtags=result_data.get("hashtags", [])[:max_hashtags],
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
                        model=self.MODEL_ID,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=list[SentimentSchema],
                        ),
                    )

                response = self._with_retry(_call_api)

                batch_results = json.loads(response.text)

                for result_data in batch_results:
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
                    model=self.MODEL_ID,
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
        """Format social posts for prompt."""
        formatted = []
        for i, post in enumerate(posts, 1):
            content = post.get("content", "")
            author = post.get("author_username", "unknown")
            platform = post.get("platform", "unknown")
            formatted.append(f"Post {i} (@{author} on {platform}):\n{content}\n")
        return "\n".join(formatted)

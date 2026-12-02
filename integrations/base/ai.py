"""
AI analysis interface for NLP and content analysis.

Defines the contract for AI-powered signal discovery, sentiment analysis,
and narrative identification (prompts and parsing in Sentinel, generation
through the BeeSoft Social API).
"""
from abc import abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .provider import BaseProvider


@dataclass
class TopicData:
    """A discovered topic with relevance information."""
    name: str
    relevance_score: float
    related_keywords: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "relevance_score": self.relevance_score,
            "related_keywords": self.related_keywords,
        }


@dataclass
class SignalDiscoveryResult:
    """
    Result of AI-powered signal discovery from news articles.

    Contains extracted keywords, hashtags, and topics with confidence scores.
    """
    keywords: List[str]
    hashtags: List[str]
    topics: List[TopicData]
    confidence_scores: Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "keywords": self.keywords,
            "hashtags": self.hashtags,
            "topics": [t.to_dict() for t in self.topics],
            "confidence_scores": self.confidence_scores,
        }


@dataclass
class AspectSentiment:
    """Sentiment for a specific aspect of content."""
    aspect: str
    sentiment: str  # positive, neutral, negative
    confidence: float

    def to_dict(self) -> dict:
        return {
            "aspect": self.aspect,
            "sentiment": self.sentiment,
            "confidence": self.confidence,
        }


@dataclass
class SentimentResult:
    """
    Result of sentiment analysis.

    Contains overall sentiment, optional aspect-level breakdown, an emotion
    probability vector (anger/joy/sadness/surprise, sums to ~1), and
    independent content-flag probabilities (hate_speech/harassment/
    incitement) used by the alerts pipeline.

    post_index is the position, in the list given to analyze_sentiment, of the post this result is for. The model may
    return fewer results than posts (a post the model skipped), so callers pair results with posts by post_index, never
    by list position: a shifted pairing would attach one author's flags to another author's post.
    """
    sentiment: str  # positive, neutral, negative
    confidence: float
    summary: str
    aspects: List[AspectSentiment] = field(default_factory=list)
    emotions: Dict[str, float] = field(default_factory=dict)
    flags: Dict[str, float] = field(default_factory=dict)
    post_index: Optional[int] = None

    def to_dict(self) -> dict:
        return {
            "post_index": self.post_index,
            "sentiment": self.sentiment,
            "confidence": self.confidence,
            "summary": self.summary,
            "aspects": [a.to_dict() for a in self.aspects],
            "emotions": self.emotions,
            "flags": self.flags,
        }


@dataclass
class EntityData:
    """An identified entity (person, organization, location, etc.)."""
    name: str
    entity_type: str  # person, organization, location, event
    mentions: int = 1
    sentiment: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.entity_type,
            "mentions": self.mentions,
            "sentiment": self.sentiment,
        }


@dataclass
class ThemeData:
    """An identified narrative theme."""
    theme: str
    prevalence: float
    supporting_evidence: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "theme": self.theme,
            "prevalence": self.prevalence,
            "supporting_evidence": self.supporting_evidence,
        }


@dataclass
class NarrativeResult:
    """
    Result of narrative analysis.

    Identifies dominant narratives, themes, and entities in content.
    """
    dominant_narratives: List[str]
    themes: List[ThemeData]
    entities: List[EntityData]
    summary: str

    def to_dict(self) -> dict:
        return {
            "dominant_narratives": self.dominant_narratives,
            "themes": [t.to_dict() for t in self.themes],
            "entities": [e.to_dict() for e in self.entities],
            "summary": self.summary,
        }


class AIAnalysisProviderInterface(BaseProvider):
    """
    Abstract interface for AI/NLP analysis.

    Implementations must inherit from this class and implement the
    abstract methods.
    """

    @abstractmethod
    def discover_signals(
        self,
        articles: List[dict],
        max_keywords: int = 20,
        max_hashtags: int = 10,
    ) -> SignalDiscoveryResult:
        """
        Extract signals (keywords, hashtags, topics) from news articles.

        Args:
            articles: List of article dictionaries with title and content.
            max_keywords: Maximum number of keywords to extract.
            max_hashtags: Maximum number of hashtags to generate.

        Returns:
            SignalDiscoveryResult with extracted signals.

        Raises:
            IntegrationError: If the AI analysis fails.
        """
        pass

    @abstractmethod
    def analyze_sentiment(
        self,
        posts: List[dict],
        include_aspects: bool = True,
    ) -> List[SentimentResult]:
        """
        Analyze sentiment of social media posts.

        Args:
            posts: List of post dictionaries with content.
            include_aspects: Whether to include aspect-level analysis.

        Returns:
            One SentimentResult per post the model answered for, each with post_index set to that post's position in
            posts. Posts the model skipped have no result.

        Raises:
            IntegrationError: If the AI analysis fails.
        """
        pass

    @abstractmethod
    def analyze_narrative(
        self,
        posts: List[dict],
        context: Optional[str] = None,
    ) -> NarrativeResult:
        """
        Identify narratives and themes across posts.

        Args:
            posts: List of post dictionaries with content.
            context: Optional context about the topic being analyzed.

        Returns:
            NarrativeResult with identified narratives and themes.

        Raises:
            IntegrationError: If the AI analysis fails.
        """
        pass

    def analyze_batch(
        self,
        posts: List[dict],
        include_sentiment: bool = True,
        include_narrative: bool = True,
    ) -> dict:
        """
        Perform comprehensive analysis on a batch of posts.

        Args:
            posts: List of post dictionaries.
            include_sentiment: Whether to include sentiment analysis.
            include_narrative: Whether to include narrative analysis.

        Returns:
            Dictionary with sentiment and narrative results.
        """
        results = {}
        if include_sentiment:
            results["sentiment"] = [
                r.to_dict() for r in self.analyze_sentiment(posts)
            ]
        if include_narrative:
            results["narrative"] = self.analyze_narrative(posts).to_dict()
        return results


def model_info(service, task: str) -> dict:
    """
    Which AI produced a result, stored with every analysis result (raw_result["ai"]) for traceability: models are
    retired and replaced, and an analysis must be attributable to the model that made it.

    For the AI analysis service this is the identity the BeeSoft Social API reported after the calls:
    {"service": "beesoft-social-api", "task": task, "model": <alias>, "build": <build>}, plus
    "models": [{"model", "build"}, ...] when one step was answered by more than one identity. "model" is null when no
    call of the step succeeded. Objects without provenance get {"service": <class name>, "task": task, "model": null,
    "build": null}.
    """
    provenance = getattr(service, "provenance", None)
    if callable(provenance):
        info = provenance(task)
        if isinstance(info, dict):
            return info
    return {"service": type(service).__name__, "task": task, "model": None, "build": None}

"""
Pydantic schemas of the AI answers (structured output).

These schemas define the expected response format of each AI task. Their JSON Schema export (the *_RESPONSE_SCHEMA
constants at the end) is sent with each request to the BeeSoft Social API as `response_schema`; the service requires the
model to answer in that shape. Sentinel still reads the answers tolerantly (with defaults), not by validating them.
"""
from typing import List, Optional
from pydantic import BaseModel, Field, TypeAdapter


class TopicSchema(BaseModel):
    """Schema for a discovered topic."""
    name: str = Field(description="Topic name")
    relevance_score: float = Field(description="Relevance score between 0 and 1", ge=0, le=1)
    related_keywords: List[str] = Field(default_factory=list, description="Related keywords")


class KeywordScore(BaseModel):
    """Schema for keyword with confidence score."""
    keyword: str = Field(description="The keyword")
    score: float = Field(description="Confidence score between 0 and 1", ge=0, le=1)


class SignalDiscoverySchema(BaseModel):
    """Schema for signal discovery response."""
    keywords: List[str] = Field(description="Extracted trending keywords")
    hashtags: List[str] = Field(description="Generated hashtags for social search")
    topics: List[TopicSchema] = Field(description="Identified topics with relevance")
    keyword_scores: List[KeywordScore] = Field(
        default_factory=list,
        description="Confidence scores for keywords"
    )


class AspectSchema(BaseModel):
    """Schema for aspect-level sentiment."""
    aspect: str = Field(description="The aspect being analyzed")
    sentiment: str = Field(description="Sentiment: positive, neutral, or negative")
    confidence: float = Field(description="Confidence score", ge=0, le=1)


class EmotionScoresSchema(BaseModel):
    """Probability for each of the four supported emotions (sums to ~1)."""
    anger: float = Field(description="Probability of anger", ge=0, le=1)
    joy: float = Field(description="Probability of joy", ge=0, le=1)
    sadness: float = Field(description="Probability of sadness", ge=0, le=1)
    surprise: float = Field(description="Probability of surprise", ge=0, le=1)


class ContentFlagsSchema(BaseModel):
    """Probability that the post contains each flagged content category (independent)."""
    hate_speech: float = Field(
        description="Probability the post is hate speech",
        ge=0, le=1,
    )
    harassment: float = Field(
        description="Probability the post is harassment / abuse aimed at an individual",
        ge=0, le=1,
    )
    incitement: float = Field(
        description="Probability the post incites violence or signals imminent crisis",
        ge=0, le=1,
    )


class SentimentSchema(BaseModel):
    """Schema for sentiment analysis response."""
    post_number: int = Field(description="The number of the post this result is for, as given in the prompt (Post 1 is 1)")
    sentiment: str = Field(description="Overall sentiment: positive, neutral, or negative")
    confidence: float = Field(description="Confidence score", ge=0, le=1)
    summary: str = Field(description="Brief summary of sentiment reasoning")
    aspects: List[AspectSchema] = Field(
        default_factory=list,
        description="Aspect-level sentiment breakdown"
    )
    emotions: EmotionScoresSchema = Field(
        description="Probability vector across anger/joy/sadness/surprise"
    )
    flags: ContentFlagsSchema = Field(
        description="Independent probability per content-flag category (hate_speech / harassment / incitement)"
    )


class BatchSentimentSchema(BaseModel):
    """Schema for batch sentiment analysis."""
    results: List[SentimentSchema] = Field(description="Sentiment for each post")
    overall_sentiment: str = Field(description="Aggregate sentiment")
    overall_confidence: float = Field(description="Aggregate confidence")


class EntitySchema(BaseModel):
    """Schema for an identified entity."""
    name: str = Field(description="Entity name")
    type: str = Field(description="Entity type: person, organization, location, event")
    mentions: int = Field(default=1, description="Number of mentions")
    sentiment: Optional[str] = Field(default=None, description="Associated sentiment")


class ThemeSchema(BaseModel):
    """Schema for a narrative theme."""
    theme: str = Field(description="Theme description")
    prevalence: float = Field(description="How prevalent this theme is", ge=0, le=1)
    supporting_evidence: List[str] = Field(
        default_factory=list,
        description="Example quotes or evidence"
    )


class NarrativeSchema(BaseModel):
    """Schema for narrative analysis response."""
    dominant_narratives: List[str] = Field(description="Main narratives identified")
    themes: List[ThemeSchema] = Field(description="Thematic breakdown")
    entities: List[EntitySchema] = Field(description="Key entities mentioned")
    summary: str = Field(description="Summary of narrative analysis")


# The JSON Schema sent as `response_schema` for each task (pydantic's export, with $defs/$ref, anyOf with null, titles
# and defaults). Changing a model above changes what the model is asked for: re-run `manage.py evaluate_ai`.
DISCOVERY_RESPONSE_SCHEMA = TypeAdapter(SignalDiscoverySchema).json_schema()
SENTIMENT_RESPONSE_SCHEMA = TypeAdapter(List[SentimentSchema]).json_schema()
NARRATIVE_RESPONSE_SCHEMA = TypeAdapter(NarrativeSchema).json_schema()

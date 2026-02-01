"""
Enumerations for Project Sentinel.

Standardized enums for consistent status tracking and classification.
"""
from enum import Enum


class FlowType(str, Enum):
    """Type of Sentinel Flow."""
    AUTONOMOUS = "autonomous"
    DIRECTED = "directed"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class FlowStatus(str, Enum):
    """Status of a Sentinel Flow execution."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]

    @property
    def is_terminal(self) -> bool:
        """Check if this is a terminal status."""
        return self in (FlowStatus.COMPLETED, FlowStatus.FAILED, FlowStatus.CANCELLED)

    @property
    def is_active(self) -> bool:
        """Check if this is an active status."""
        return self in (FlowStatus.PENDING, FlowStatus.RUNNING)


class SignalStatus(str, Enum):
    """Status of a discovered signal."""
    ACTIVE = "active"
    PROCESSED = "processed"
    ARCHIVED = "archived"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class SignalSource(str, Enum):
    """Source of signal discovery."""
    MANUAL = "manual"
    AI_DISCOVERED = "ai_discovered"
    NEWS_EXTRACTED = "news_extracted"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class SentimentType(str, Enum):
    """Sentiment classification."""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class Platform(str, Enum):
    """Social media platforms."""
    TWITTER = "twitter"
    INSTAGRAM = "instagram"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class AnalysisType(str, Enum):
    """Type of AI analysis."""
    SIGNAL_DISCOVERY = "signal_discovery"
    SENTIMENT = "sentiment"
    NARRATIVE = "narrative"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class EnrichmentType(str, Enum):
    """Type of enrichment operation."""
    PROFILE = "profile"
    THREAD = "thread"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class Module(str, Enum):
    """Application modules for permission control."""
    USERS = "users"
    SIGNALS = "signals"
    LISTENING = "listening"
    FLOWS = "flows"
    ANALYSIS = "analysis"
    ENRICHMENT = "enrichment"
    REPORTING = "reporting"
    SYSTEM = "system"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class Action(str, Enum):
    """Actions that can be performed on modules."""
    VIEW = "view"
    CREATE = "create"
    EDIT = "edit"
    DELETE = "delete"
    ARCHIVE = "archive"
    ACTIVATE = "activate"
    ENRICH = "enrich"
    EXPORT = "export"
    GENERATE_REPORT = "generate_report"
    DOWNLOAD = "download"
    INITIATE_FLOW = "initiate_flow"
    CANCEL_FLOW = "cancel_flow"
    MANAGE_USERS = "manage_users"
    VIEW_SYSTEM = "view_system"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class RoleLevel:
    """Role levels for hierarchical permission checking."""
    VIEWER = 10
    ANALYST = 20
    OPERATOR = 30
    ADMINISTRATOR = 40

    CHOICES = [
        (VIEWER, "Viewer"),
        (ANALYST, "Analyst"),
        (OPERATOR, "Operator"),
        (ADMINISTRATOR, "Administrator"),
    ]

    @classmethod
    def get_level_name(cls, level: int) -> str:
        """Get the name for a given level."""
        for lvl, name in cls.CHOICES:
            if lvl == level:
                return name
        return "Unknown"

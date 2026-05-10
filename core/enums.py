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


class EmotionType(str, Enum):
    """Emotion classification from social posts."""
    ANGER = "anger"
    JOY = "joy"
    SADNESS = "sadness"
    SURPRISE = "surprise"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class FlagType(str, Enum):
    """Type of content flag raised against a social post."""
    HATE_SPEECH = "hate_speech"
    HARASSMENT = "harassment"
    INCITEMENT = "incitement"            # incitement to violence or crisis
    KEYWORD_MATCH = "keyword_match"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class FlagSource(str, Enum):
    """How a content flag was raised."""
    AI = "ai"
    KEYWORD = "keyword"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class AlertStatus(str, Enum):
    """Lifecycle status of an alert in the operator inbox."""
    NEW = "new"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class SeverityBand(str, Enum):
    """Severity bands derived from the 0-100 score."""
    LOW = "low"            # 0-39
    MEDIUM = "medium"      # 40-59
    HIGH = "high"          # 60-79
    CRITICAL = "critical"  # 80-100

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]

    @classmethod
    def from_score(cls, score: int) -> "SeverityBand":
        """Map a 0-100 score to its band."""
        if score >= 80:
            return cls.CRITICAL
        if score >= 60:
            return cls.HIGH
        if score >= 40:
            return cls.MEDIUM
        return cls.LOW

    @classmethod
    def rank(cls, value: str) -> int:
        """Numeric ranking used for re-email escalation checks (empty string < low < ...)."""
        order = ["", cls.LOW.value, cls.MEDIUM.value, cls.HIGH.value, cls.CRITICAL.value]
        try:
            return order.index(value)
        except ValueError:
            return 0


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
    ALERTS = "alerts"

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
    SCHEDULE_FLOW = "schedule_flow"
    CANCEL_SCHEDULE = "cancel_schedule"
    ACKNOWLEDGE_ALERT = "acknowledge_alert"
    RESOLVE_ALERT = "resolve_alert"
    DISMISS_ALERT = "dismiss_alert"
    MANAGE_WATCHLIST = "manage_watchlist"
    MANAGE_USERS = "manage_users"
    VIEW_SYSTEM = "view_system"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class ScheduleFrequency(str, Enum):
    """Cadence for recurring flow schedules."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"

    @classmethod
    def choices(cls):
        return [(item.value, item.name.replace("_", " ").title()) for item in cls]


class OverlapPolicy(str, Enum):
    """Policy for handling overlapping scheduled fires."""
    SKIP_IF_RUNNING = "skip_if_running"
    QUEUE_ANYWAY = "queue_anyway"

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

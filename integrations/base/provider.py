"""
Base provider interface for all external service integrations.

All service providers must inherit from BaseProvider and implement
the required abstract methods.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

from django.conf import settings


@dataclass
class ProviderConfig:
    """
    Configuration for a service provider.

    Attributes:
        api_key: API key for authentication.
        base_url: Optional base URL override.
        timeout: Request timeout in seconds.
        max_retries: Maximum retry attempts for failed requests.
        extra: Additional provider-specific configuration.
    """
    api_key: str
    base_url: Optional[str] = None
    timeout: int = 30
    max_retries: int = 3
    extra: dict = field(default_factory=dict)


class BaseProvider(ABC):
    """
    Abstract base class for all service providers.

    Defines the contract that all provider implementations must follow.
    """

    # Provider identifier (override in subclass)
    provider_name: str = "base"

    def __init__(self, config: ProviderConfig):
        """
        Initialize provider with configuration.

        Args:
            config: Provider configuration.
        """
        self.config = config
        self._validate_config()

    @abstractmethod
    def _validate_config(self) -> None:
        """
        Validate provider-specific configuration.

        Raises:
            ValueError: If configuration is invalid.
        """
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """
        Check if the provider is accessible and working.

        Returns:
            True if provider is healthy, False otherwise.
        """
        pass

    @classmethod
    def from_settings(cls) -> "BaseProvider":
        """
        Create provider instance from Django settings.

        This method should be overridden by subclasses to read
        their specific settings.

        Returns:
            Configured provider instance.
        """
        raise NotImplementedError(
            f"{cls.__name__} must implement from_settings()"
        )

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} provider={self.provider_name}>"

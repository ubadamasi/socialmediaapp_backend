"""
Exceptions for the integrations module.

Specific exceptions for integration-related errors.
"""
from common.exceptions import SentinelException


class IntegrationError(SentinelException):
    """
    Base exception for integration failures.

    Used when external service calls fail.
    """
    def __init__(
        self,
        message: str,
        provider: str = None,
        original_error: Exception = None,
    ):
        self.provider = provider
        self.original_error = original_error
        super().__init__(message, code="INTEGRATION_ERROR")


class ProviderNotFoundError(SentinelException):
    """
    Raised when a provider is not registered.

    Used when looking up providers in the registry.
    """
    def __init__(self, provider_name: str, provider_type: str = None):
        self.provider_name = provider_name
        self.provider_type = provider_type
        message = f"Provider '{provider_name}' not found"
        if provider_type:
            message += f" for type '{provider_type}'"
        super().__init__(message, code="PROVIDER_NOT_FOUND")


class ProviderConfigurationError(SentinelException):
    """
    Raised when provider configuration is invalid.

    Used when API keys or settings are missing or invalid.
    """
    def __init__(self, message: str, provider: str = None):
        self.provider = provider
        super().__init__(message, code="PROVIDER_CONFIG_ERROR")


class RateLimitError(IntegrationError):
    """
    Raised when API rate limit is exceeded.

    Includes retry information when available.
    """
    def __init__(
        self,
        message: str,
        provider: str = None,
        retry_after: int = None,
    ):
        self.retry_after = retry_after
        super().__init__(message, provider)
        self.code = "RATE_LIMIT_EXCEEDED"


class APIResponseError(IntegrationError):
    """
    Raised when API returns an error response.

    Contains the status code and response body.
    """
    def __init__(
        self,
        message: str,
        provider: str = None,
        status_code: int = None,
        response_body: dict = None,
    ):
        self.status_code = status_code
        self.response_body = response_body
        super().__init__(message, provider)
        self.code = "API_RESPONSE_ERROR"

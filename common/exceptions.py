"""
Custom exceptions for Project Sentinel.

Hierarchical exception structure for consistent error handling.
"""


class SentinelException(Exception):
    """
    Base exception for all Project Sentinel errors.

    All custom exceptions should inherit from this class.
    """
    def __init__(self, message: str = "An error occurred", code: str = None):
        self.message = message
        self.code = code or self.__class__.__name__
        super().__init__(self.message)


class ValidationError(SentinelException):
    """
    Raised when business validation fails.

    Used for invalid input data or business rule violations.
    """
    pass


class IntegrationError(SentinelException):
    """
    Raised when external service integration fails.

    Used for API errors, timeouts, and connection failures.
    """
    def __init__(
        self,
        message: str,
        provider: str = None,
        original_error: Exception = None
    ):
        self.provider = provider
        self.original_error = original_error
        super().__init__(message, code="INTEGRATION_ERROR")


class FlowExecutionError(SentinelException):
    """
    Raised when a Sentinel Flow fails during execution.

    Used for flow orchestration failures.
    """
    def __init__(
        self,
        message: str,
        step: str = None,
        flow_id: str = None
    ):
        self.step = step
        self.flow_id = flow_id
        super().__init__(message, code="FLOW_EXECUTION_ERROR")


class ConfigurationError(SentinelException):
    """
    Raised when configuration is invalid or missing.

    Used for missing API keys, invalid settings, etc.
    """
    pass


class ProviderNotFoundError(SentinelException):
    """
    Raised when a requested provider is not registered.

    Used when looking up providers in the registry.
    """
    pass

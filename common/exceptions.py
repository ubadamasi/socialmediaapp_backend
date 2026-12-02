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
    Raised when an external service call fails.

    The one base class for every integration failure: integrations.exceptions re-exports this class and derives the
    BeeSoft Social API errors from it, so `except IntegrationError` catches all of them.

    str(e) is written by Sentinel from a fixed, neutral vocabulary. Text the external service returned goes only to
    `detail` (and the logs), never into the message, so stored error messages never carry it.

    Attributes:
        provider: Which part of Sentinel made the call (e.g. "news"), when the caller says so.
        original_error: The exception this one wraps, if any.
        detail: The service's own explanation, when it gave one (not shown to users).
        request_id: The request id of the failed call, when there was one.
        code: The service's error code when it gave one, otherwise the class default.
    """
    default_code = "INTEGRATION_ERROR"

    def __init__(
        self,
        message: str,
        provider: str = None,
        original_error: Exception = None,
        *,
        code: str = None,
        detail: str = None,
        request_id: str = None,
    ):
        self.provider = provider
        self.original_error = original_error
        self.detail = detail
        self.request_id = request_id
        super().__init__(message, code=code or self.default_code)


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


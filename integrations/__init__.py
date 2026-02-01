"""
Integrations module for external service providers.

This module provides a service-agnostic integration layer that allows
swapping providers without changing business logic.
"""
from .registry import ProviderRegistry, get_provider
from .exceptions import (
    IntegrationError,
    ProviderNotFoundError,
    ProviderConfigurationError,
    RateLimitError,
    APIResponseError,
)

__all__ = [
    "ProviderRegistry",
    "get_provider",
    "IntegrationError",
    "ProviderNotFoundError",
    "ProviderConfigurationError",
    "RateLimitError",
    "APIResponseError",
]

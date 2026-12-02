"""
Integration layer: news, social search, AI analysis and scraping, all through one external service, the BeeSoft Social
API (one URL and one client key; see integrations.client). The flow steps get their services from ProviderRegistry.
"""
from .registry import ProviderRegistry
from .exceptions import (
    IntegrationError,
    SocialApiError,
    ServiceConfigurationError,
    ServiceAuthError,
    CapabilityDisabledError,
    RateLimitError,
    APIResponseError,
    ServiceUnavailableError,
    ServiceTimeoutError,
)

__all__ = [
    "ProviderRegistry",
    "IntegrationError",
    "SocialApiError",
    "ServiceConfigurationError",
    "ServiceAuthError",
    "CapabilityDisabledError",
    "RateLimitError",
    "APIResponseError",
    "ServiceUnavailableError",
    "ServiceTimeoutError",
]

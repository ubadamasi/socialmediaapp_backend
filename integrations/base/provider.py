"""
Base class of the integration services.

Every capability (news, social, AI, scraping) is served by the BeeSoft Social API. A service is bound to a
SocialApiClient (integrations.client) and implements one of the interfaces in this package.
"""
from abc import ABC

from integrations import client as social_api
from integrations.exceptions import IntegrationError

# Capability states (from GET /v1/status) in which calls are expected to work. "unknown" means no call has been made
# since the service started, which is not a fault.
WORKING_STATES = ("ok", "unknown")


class BaseProvider(ABC):
    """
    Abstract base class for the integration services.

    Attributes:
        capability: The capability this service calls ("news", "social", "ai" or "scraping").
        client: The SocialApiClient the calls go through.
    """

    capability: str = ""

    def __init__(self, client: "social_api.SocialApiClient"):
        self.client = client

    @classmethod
    def from_settings(cls) -> "BaseProvider":
        """A service bound to this process's client. Raises ServiceConfigurationError when it is not configured."""
        return cls(social_api.get_client())

    def health_check(self) -> bool:
        """True when the service reports this capability as enabled for this deployment and working."""
        try:
            status = self.client.status()
        except IntegrationError:
            return False
        state = (status.get("capabilities") or {}).get(self.capability)
        if not isinstance(state, dict):
            return False
        return bool(state.get("enabled_for_client")) and state.get("status") in WORKING_STATES

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} capability={self.capability}>"

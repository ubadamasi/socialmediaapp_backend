"""Integrations app configuration."""
from django.apps import AppConfig


class IntegrationsConfig(AppConfig):
    """The integration layer (BeeSoft Social API client and services) and its management commands."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'integrations'

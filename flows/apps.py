"""Flows application configuration."""

from django.apps import AppConfig


class FlowsConfig(AppConfig):
    """Configuration for the flows application."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "flows"
    verbose_name = "Flow Orchestration"

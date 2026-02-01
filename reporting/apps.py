"""Reporting application configuration."""

from django.apps import AppConfig


class ReportingConfig(AppConfig):
    """Configuration for the reporting application."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "reporting"
    verbose_name = "Reporting & Dashboard"

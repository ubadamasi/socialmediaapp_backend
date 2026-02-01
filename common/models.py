"""
Base models for Project Sentinel.

These abstract models provide common functionality for all domain models.
"""
import uuid

from django.db import models


class TimeStampedModel(models.Model):
    """
    Abstract base model with created and updated timestamps.

    Automatically tracks when records are created and last modified.
    """
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    """
    Abstract base model with UUID primary key.

    Uses UUID4 for globally unique identifiers instead of auto-incrementing integers.
    """
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    class Meta:
        abstract = True


class BaseModel(UUIDModel, TimeStampedModel):
    """
    Combined abstract base model for all domain models.

    Provides:
    - UUID primary key
    - created_at timestamp
    - updated_at timestamp
    """
    class Meta:
        abstract = True
        ordering = ['-created_at']

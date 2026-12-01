"""
Field-level encryption for secrets kept in the database (MFA secrets): Fernet (AES-128-CBC with HMAC-SHA256),
keyed by FIELD_ENCRYPTION_KEY. Production requires the key (settings.production; deploy/setup.sh generates it, and it
must never change once secrets are stored). Development and tests derive one from SECRET_KEY.
"""
import base64
import hashlib
from functools import lru_cache

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings

__all__ = ["encrypt", "decrypt", "InvalidToken"]


@lru_cache(maxsize=4)
def _fernet(key, secret_key):
    if not key:
        key = base64.urlsafe_b64encode(hashlib.sha256(f"sentinel-field-encryption:{secret_key}".encode()).digest())
    return Fernet(key)


def _current():
    return _fernet(getattr(settings, "FIELD_ENCRYPTION_KEY", "") or "", settings.SECRET_KEY)


def encrypt(text: str) -> str:
    return _current().encrypt(text.encode()).decode()


def decrypt(token: str) -> str:
    return _current().decrypt(token.encode()).decode()

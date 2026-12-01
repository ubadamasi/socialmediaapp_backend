"""
Multi-factor authentication: one authenticator-app device (TOTP, RFC 6238) per user, plus one-time recovery codes.

The TOTP secret is encrypted at rest (common.crypto); recovery codes are stored only as salted SHA-256 hashes. Five
wrong codes in a row lock the second step for 15 minutes.
"""
from django.conf import settings
from django.db import models
from django.utils import timezone

from common.crypto import decrypt, encrypt


class TOTPDevice(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="totp_device")
    secret_encrypted = models.TextField()
    confirmed_at = models.DateTimeField(null=True, blank=True, help_text="Empty until the first code is confirmed.")
    last_used_step = models.BigIntegerField(null=True, blank=True, help_text="A code is accepted once only.")
    failed_attempts = models.PositiveSmallIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "mfa_totp_devices"

    def __str__(self):
        return f"TOTP for {self.user} ({'confirmed' if self.confirmed else 'pending'})"

    @property
    def confirmed(self):
        return self.confirmed_at is not None

    @property
    def secret(self):
        return decrypt(self.secret_encrypted)

    @secret.setter
    def secret(self, value):
        self.secret_encrypted = encrypt(value)

    @property
    def is_locked(self):
        return self.locked_until is not None and self.locked_until > timezone.now()


class RecoveryCode(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mfa_recovery_codes")
    salt = models.CharField(max_length=32)
    code_hash = models.CharField(max_length=64)
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "mfa_recovery_codes"

    def __str__(self):
        return f"Recovery code for {self.user} ({'used' if self.used_at else 'unused'})"

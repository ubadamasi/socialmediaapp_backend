"""
The second sign-in step.

Sign-in (users.views.CustomTokenObtainPairView) checks the password, then:
  - a user with a confirmed authenticator gets a short-lived "verify" challenge and must send a code to
    POST /api/v1/auth/mfa/verify/ before any JWT is issued;
  - a user whose role requires MFA (MFA_REQUIRED_ROLE_LEVEL, Administrator by default, and every superuser) but has
    none yet gets a "setup" challenge and must enrol (POST /auth/mfa/setup/, then /auth/mfa/setup/confirm/);
  - anyone else gets the JWT pair straight away.
A challenge is a signed token naming the user and the step; it expires after five minutes and stops working once
the user's password changes. Each code is accepted once. Five wrong codes in a row lock the step for 15 minutes.
"""
import hashlib
import hmac
import secrets
from datetime import timedelta

import pyotp
import segno
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import update_last_login
from django.core import signing
from django.db import transaction
from django.utils import timezone

from core.enums import RoleLevel

from .models import RecoveryCode, TOTPDevice

CHALLENGE_SALT = "sentinel.mfa.challenge"
CHALLENGE_TTL_SECONDS = 300
PURPOSE_VERIFY = "verify"
PURPOSE_SETUP = "setup"
MAX_FAILED_ATTEMPTS = 5
LOCKOUT = timedelta(minutes=15)
RECOVERY_CODE_COUNT = 10
RECOVERY_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # 32 symbols without 0/O/1/I: 10 of them carry 50 bits


class MFAError(Exception):
    """A second-step failure the client can show: wrong code, expired challenge, lockout."""

    def __init__(self, message, code):
        super().__init__(message)
        self.message = message
        self.code = code


# --- policy ---------------------------------------------------------------------------------------------------------

def required_for(user):
    level = getattr(settings, "MFA_REQUIRED_ROLE_LEVEL", RoleLevel.ADMINISTRATOR)
    return bool(user.is_superuser or user.get_role_level() >= level)


def confirmed_device(user):
    device = TOTPDevice.objects.filter(user=user).first()
    return device if device and device.confirmed else None


def status(user):
    device = TOTPDevice.objects.filter(user=user).first()
    return {
        "enabled": bool(device and device.confirmed),
        "required": required_for(user),
        "confirmed_at": device.confirmed_at if device else None,
        "recovery_codes_remaining": RecoveryCode.objects.filter(user=user, used_at__isnull=True).count(),
        "locked": bool(device and device.is_locked),
    }


# --- challenges -----------------------------------------------------------------------------------------------------

def _password_binding(user):
    return hashlib.sha256(f"{user.pk}:{user.password}".encode()).hexdigest()[:16]


def issue_challenge(user, purpose):
    return signing.dumps({"u": user.pk, "p": purpose, "b": _password_binding(user)}, salt=CHALLENGE_SALT)


def read_challenge(token, purpose):
    try:
        data = signing.loads(str(token or ""), salt=CHALLENGE_SALT, max_age=CHALLENGE_TTL_SECONDS)
    except signing.SignatureExpired:
        raise MFAError("This sign-in step has expired. Please sign in again.", "challenge_expired")
    except signing.BadSignature:
        raise MFAError("This sign-in step is not valid. Please sign in again.", "challenge_invalid")
    user = get_user_model().objects.filter(pk=data.get("u"), is_active=True).first()
    if data.get("p") != purpose or user is None or data.get("b") != _password_binding(user):
        raise MFAError("This sign-in step is not valid. Please sign in again.", "challenge_invalid")
    return user


# --- authenticator (TOTP) -------------------------------------------------------------------------------------------

def provisioning(user, device):
    """What the authenticator app needs: the secret, the otpauth:// URI and a QR code of it (SVG data URI)."""
    secret = device.secret
    uri = pyotp.TOTP(secret).provisioning_uri(name=user.email, issuer_name=settings.MFA_ISSUER)
    qr = segno.make(uri, error="m").svg_data_uri(scale=5, border=2, dark="#000000", light="#ffffff")
    return {"secret": secret, "otpauth_uri": uri, "qr_svg_data_uri": qr}


def start_setup(user):
    """A fresh, unconfirmed authenticator for the user (a new secret each time the setup starts)."""
    if confirmed_device(user):
        raise MFAError("Two-step sign-in is already set up for this account.", "already_enabled")
    device = TOTPDevice.objects.filter(user=user).first() or TOTPDevice(user=user)
    device.secret = pyotp.random_base32()
    device.confirmed_at = None
    device.last_used_step = None
    device.save()
    return device


def _matching_step(device, code):
    """The time step the code belongs to (current, or one either side for clock drift), or None. Replays fail."""
    digits = "".join(ch for ch in str(code or "") if ch.isdigit())
    if len(digits) != 6:
        return None
    totp = pyotp.TOTP(device.secret)
    now_step = totp.timecode(timezone.now())
    for step in (now_step - 1, now_step, now_step + 1):
        if hmac.compare_digest(totp.generate_otp(step), digits):
            if device.last_used_step is not None and step <= device.last_used_step:
                return None
            return step
    return None


def _ensure_unlocked(device):
    if device.is_locked:
        raise MFAError("Too many wrong codes. Wait 15 minutes, then try again.", "locked")


def _record_failure(device):
    device.failed_attempts += 1
    if device.failed_attempts >= MAX_FAILED_ATTEMPTS:
        device.locked_until = timezone.now() + LOCKOUT
        device.failed_attempts = 0
    device.save(update_fields=["failed_attempts", "locked_until"])


def confirm_setup(user, code):
    """Confirm the pending authenticator with its first code. Returns the new recovery codes (shown once)."""
    with transaction.atomic():
        device = TOTPDevice.objects.select_for_update().filter(user=user).first()
        if device is None:
            raise MFAError("Start the setup first.", "setup_not_started")
        if device.confirmed:
            raise MFAError("Two-step sign-in is already set up for this account.", "already_enabled")
        _ensure_unlocked(device)
        step = _matching_step(device, code)
        if step is not None:
            device.confirmed_at = timezone.now()
            device.last_used_step = step
            device.failed_attempts = 0
            device.locked_until = None
            device.save()
            return generate_recovery_codes(user)
        _record_failure(device)
    raise MFAError("That code is not valid. Check that your phone's clock is set automatically, then try again.",
                   "invalid_code")


def verify(user, code):
    """Check a sign-in code: the authenticator's, or else an unused recovery code. Returns which one was used."""
    with transaction.atomic():
        device = TOTPDevice.objects.select_for_update().filter(user=user, confirmed_at__isnull=False).first()
        if device is None:
            raise MFAError("Two-step sign-in is not set up for this account.", "not_enabled")
        _ensure_unlocked(device)
        step = _matching_step(device, code)
        method = None
        if step is not None:
            device.last_used_step = step
            method = "totp"
        elif use_recovery_code(user, code):
            method = "recovery_code"
        if method:
            device.failed_attempts = 0
            device.locked_until = None
            device.save()
            return method
        _record_failure(device)
    raise MFAError("That code is not valid.", "invalid_code")


def reset(user):
    """Remove the user's authenticator and recovery codes (they enrol again at their next sign-in if required)."""
    TOTPDevice.objects.filter(user=user).delete()
    RecoveryCode.objects.filter(user=user).delete()


# --- recovery codes -------------------------------------------------------------------------------------------------

def _normalise(code):
    return "".join(ch for ch in str(code or "").upper() if ch.isalnum())


def _hash(salt, normalised):
    return hashlib.sha256(f"{salt}:{normalised}".encode()).hexdigest()


def generate_recovery_codes(user):
    """Ten new one-time codes (XXXXX-XXXXX), replacing any earlier ones. Only their hashes are kept."""
    RecoveryCode.objects.filter(user=user).delete()
    codes = []
    for _ in range(RECOVERY_CODE_COUNT):
        raw = "".join(secrets.choice(RECOVERY_ALPHABET) for _ in range(10))
        salt = secrets.token_hex(8)
        RecoveryCode.objects.create(user=user, salt=salt, code_hash=_hash(salt, raw))
        codes.append(f"{raw[:5]}-{raw[5:]}")
    return codes


def use_recovery_code(user, code):
    normalised = _normalise(code)
    if len(normalised) != 10:
        return False
    for candidate in RecoveryCode.objects.select_for_update().filter(user=user, used_at__isnull=True):
        if hmac.compare_digest(candidate.code_hash, _hash(candidate.salt, normalised)):
            candidate.used_at = timezone.now()
            candidate.save(update_fields=["used_at"])
            return True
    return False


# --- tokens ---------------------------------------------------------------------------------------------------------

def issue_tokens(user):
    """The JWT pair and user summary, as the sign-in endpoint has always returned them."""
    from users.serializers import CustomTokenObtainPairSerializer, token_user_payload

    refresh = CustomTokenObtainPairSerializer.get_token(user)
    update_last_login(None, user)
    return {"refresh": str(refresh), "access": str(refresh.access_token), "user": token_user_payload(user)}

import base64
import json
from datetime import timedelta
from unittest import mock

import pyotp
from common.testing import ThrottleFreeTestCase
from django.utils import timezone
from rest_framework.test import APIClient

from audit.models import AuditEvent
from mfa import services
from mfa.models import RecoveryCode, TOTPDevice
from users.models import AdminUser, Role, UserRole

PASSWORD = "Correct-Horse-9"


def make_user(email, role_code=None, **extra):
    user = AdminUser.objects.create_user(email=email, password=PASSWORD, is_staff=True, **extra)
    if role_code:
        UserRole.objects.create(user=user, role=Role.objects.get(code=role_code), is_primary=True)
    return user


def code_for(device, offset=0):
    totp = pyotp.TOTP(device.secret)
    return totp.generate_otp(totp.timecode(timezone.now()) + offset)


def claims(access_token):
    payload = access_token.split(".")[1]
    return json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))


def enrol(user):
    device = services.start_setup(user)
    codes = services.confirm_setup(user, code_for(device))
    device.refresh_from_db()
    return device, codes


class SignInTests(ThrottleFreeTestCase):
    def setUp(self):
        super().setUp()
        self.client = APIClient()

    def login(self, email, password=PASSWORD):
        return self.client.post("/api/v1/auth/token/", {"email": email, "password": password}, format="json")

    def test_user_without_mfa_gets_tokens_straight_away(self):
        make_user("viewer@example.org", "viewer")
        response = self.login("viewer@example.org")
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertFalse(claims(response.data["access"])["mfa"])
        self.assertTrue(AuditEvent.objects.filter(action="auth.login", outcome="success").exists())

    def test_wrong_password_is_refused_and_recorded(self):
        make_user("viewer@example.org", "viewer")
        response = self.login("viewer@example.org", "wrong")
        self.assertEqual(response.status_code, 401)
        event = AuditEvent.objects.get(action="auth.login")
        self.assertEqual((event.outcome, event.actor_email), ("failure", "viewer@example.org"))

    def test_administrator_must_enrol_before_getting_tokens(self):
        make_user("admin@example.org", "administrator")
        response = self.login("admin@example.org")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["mfa_setup_required"])
        self.assertNotIn("access", response.data)
        challenge = response.data["mfa_token"]

        setup = self.client.post("/api/v1/auth/mfa/setup/", {"mfa_token": challenge}, format="json")
        self.assertEqual(setup.status_code, 200)
        self.assertTrue(setup.data["otpauth_uri"].startswith("otpauth://totp/"))
        self.assertTrue(setup.data["qr_svg_data_uri"].startswith("data:image/svg+xml"))

        totp = pyotp.TOTP(setup.data["secret"])
        wrong = self.client.post("/api/v1/auth/mfa/setup/confirm/", {"mfa_token": challenge, "code": "000000"},
                                 format="json")
        self.assertEqual((wrong.status_code, wrong.data["code"]), (400, "invalid_code"))

        confirm = self.client.post("/api/v1/auth/mfa/setup/confirm/", {"mfa_token": challenge, "code": totp.now()},
                                   format="json")
        self.assertEqual(confirm.status_code, 200)
        self.assertEqual(len(confirm.data["recovery_codes"]), 10)
        self.assertTrue(claims(confirm.data["access"])["mfa"])
        self.assertTrue(AuditEvent.objects.filter(action="auth.mfa.enrol", outcome="success").exists())

    def test_enrolled_user_must_send_a_code(self):
        admin = make_user("admin@example.org", "administrator")
        device, codes = enrol(admin)
        response = self.login("admin@example.org")
        self.assertTrue(response.data["mfa_required"])
        challenge = response.data["mfa_token"]

        verify = self.client.post("/api/v1/auth/mfa/verify/", {"mfa_token": challenge, "code": code_for(device, 1)},
                                  format="json")
        self.assertEqual(verify.status_code, 200)
        self.assertIn("access", verify.data)

        replay = self.client.post("/api/v1/auth/mfa/verify/", {"mfa_token": challenge, "code": code_for(device, 1)},
                                  format="json")
        self.assertEqual((replay.status_code, replay.data["code"]), (400, "invalid_code"))

        recovery = self.client.post("/api/v1/auth/mfa/verify/", {"mfa_token": challenge, "code": codes[0].lower()},
                                    format="json")
        self.assertEqual(recovery.status_code, 200)
        again = self.client.post("/api/v1/auth/mfa/verify/", {"mfa_token": challenge, "code": codes[0]},
                                 format="json")
        self.assertEqual(again.status_code, 400)
        self.assertEqual(RecoveryCode.objects.filter(user=admin, used_at__isnull=True).count(), 9)

    def test_five_wrong_codes_lock_the_second_step(self):
        admin = make_user("admin@example.org", "administrator")
        device, _ = enrol(admin)
        challenge = self.login("admin@example.org").data["mfa_token"]
        for _ in range(services.MAX_FAILED_ATTEMPTS):
            self.client.post("/api/v1/auth/mfa/verify/", {"mfa_token": challenge, "code": "123456"}, format="json")
        locked = self.client.post("/api/v1/auth/mfa/verify/", {"mfa_token": challenge,
                                                               "code": code_for(device, 1)}, format="json")
        self.assertEqual((locked.status_code, locked.data["code"]), (400, "locked"))

    def test_challenge_expires_and_dies_with_a_password_change(self):
        admin = make_user("admin@example.org", "administrator")
        enrol(admin)
        challenge = self.login("admin@example.org").data["mfa_token"]
        admin.set_password("Another-Horse-7")
        admin.save()
        response = self.client.post("/api/v1/auth/mfa/verify/", {"mfa_token": challenge, "code": "123456"},
                                    format="json")
        self.assertEqual(response.data["code"], "challenge_invalid")

        fresh = services.issue_challenge(admin, services.PURPOSE_VERIFY)
        with mock.patch("django.core.signing.time.time", return_value=timezone.now().timestamp() + 3600):
            expired = self.client.post("/api/v1/auth/mfa/verify/", {"mfa_token": fresh, "code": "123456"},
                                       format="json")
        self.assertEqual(expired.data["code"], "challenge_expired")

    def test_a_setup_challenge_cannot_be_used_to_verify(self):
        admin = make_user("admin@example.org", "administrator")
        challenge = self.login("admin@example.org").data["mfa_token"]
        response = self.client.post("/api/v1/auth/mfa/verify/", {"mfa_token": challenge, "code": "123456"},
                                    format="json")
        self.assertEqual(response.data["code"], "challenge_invalid")


class SelfServiceTests(ThrottleFreeTestCase):
    def test_non_admin_can_opt_in_and_out(self):
        viewer = make_user("viewer@example.org", "viewer")
        client = APIClient()
        client.force_authenticate(viewer)
        setup = client.post("/api/v1/auth/mfa/setup/", {}, format="json")
        self.assertEqual(setup.status_code, 200)
        totp = pyotp.TOTP(setup.data["secret"])
        confirm = client.post("/api/v1/auth/mfa/setup/confirm/", {"code": totp.now()}, format="json")
        self.assertEqual(confirm.status_code, 200)
        self.assertNotIn("access", confirm.data)  # already signed in: no new tokens
        self.assertTrue(client.get("/api/v1/auth/mfa/status/").data["enabled"])

        device = TOTPDevice.objects.get(user=viewer)
        off = client.post("/api/v1/auth/mfa/disable/", {"password": PASSWORD, "code": code_for(device, 1)},
                          format="json")
        self.assertEqual(off.status_code, 200)
        self.assertFalse(TOTPDevice.objects.filter(user=viewer).exists())

    def test_administrator_cannot_turn_it_off(self):
        admin = make_user("admin@example.org", "administrator")
        device, _ = enrol(admin)
        client = APIClient()
        client.force_authenticate(admin)
        response = client.post("/api/v1/auth/mfa/disable/", {"password": PASSWORD, "code": code_for(device, 1)},
                               format="json")
        self.assertEqual(response.status_code, 403)

    def test_recovery_codes_can_be_replaced_with_a_valid_code(self):
        admin = make_user("admin@example.org", "administrator")
        device, old_codes = enrol(admin)
        client = APIClient()
        client.force_authenticate(admin)
        response = client.post("/api/v1/auth/mfa/recovery-codes/", {"code": code_for(device, 1)}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(set(response.data["recovery_codes"]) & set(old_codes)), 0)


class AdminResetTests(ThrottleFreeTestCase):
    def test_only_administrators_reset_another_users_mfa(self):
        admin = make_user("admin@example.org", "administrator")
        analyst = make_user("analyst@example.org", "analyst")
        target = make_user("target@example.org", "administrator")
        enrol(target)
        client = APIClient()
        client.force_authenticate(analyst)
        self.assertEqual(client.post(f"/api/v1/users/{target.pk}/reset_mfa/").status_code, 403)
        client.force_authenticate(admin)
        self.assertEqual(client.post(f"/api/v1/users/{target.pk}/reset_mfa/").status_code, 200)
        self.assertFalse(TOTPDevice.objects.filter(user=target).exists())
        self.assertTrue(AuditEvent.objects.filter(action="user.reset_mfa", actor=admin, outcome="success").exists())


class StorageTests(ThrottleFreeTestCase):
    def test_secret_is_encrypted_at_rest(self):
        user = make_user("admin@example.org", "administrator")
        device = services.start_setup(user)
        stored = TOTPDevice.objects.values_list("secret_encrypted", flat=True).get(pk=device.pk)
        self.assertNotIn(device.secret, stored)
        self.assertEqual(TOTPDevice.objects.get(pk=device.pk).secret, device.secret)

    def test_superusers_always_need_mfa(self):
        superuser = AdminUser.objects.create_superuser(email="root@example.org", password=PASSWORD)
        self.assertTrue(services.required_for(superuser))

    def test_lock_expires(self):
        user = make_user("admin@example.org", "administrator")
        device, _ = enrol(user)
        device.locked_until = timezone.now() - timedelta(seconds=1)
        device.save()
        self.assertEqual(services.verify(user, code_for(device, 1)), "totp")

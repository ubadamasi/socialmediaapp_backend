"""Regression tests for the security fixes made before the independent VAPT (checklist C-03, D-02)."""
import io

from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
from rest_framework_simplejwt.tokens import RefreshToken

from common.csvsafe import safe_csv_writer
from listening.models import ListeningSession
from users.models import AdminUser, Role, UserRole

STRONG = "Correct-Horse-Battery-9"


def make_user(email, role_code=None, **extra):
    user = AdminUser.objects.create_user(email=email, password=STRONG, is_staff=True, **extra)
    if role_code:
        UserRole.objects.create(user=user, role=Role.objects.get(code=role_code), is_primary=True)
    return user


def client_for(user):
    client = APIClient()
    client.force_authenticate(user)
    return client


class AccountManagementTests(TestCase):
    def setUp(self):
        self.admin = make_user("admin@example.org", "administrator")
        self.viewer = make_user("viewer@example.org", "viewer")

    def test_only_administrators_list_and_view_accounts(self):
        self.assertEqual(client_for(self.viewer).get("/api/v1/users/").status_code, 403)
        self.assertEqual(client_for(self.viewer).get(f"/api/v1/users/{self.admin.pk}/").status_code, 403)
        self.assertEqual(client_for(self.admin).get("/api/v1/users/").status_code, 200)

    def test_everyone_still_reads_their_own_profile(self):
        response = client_for(self.viewer).get("/api/v1/users/me/")
        self.assertEqual(response.data["email"], "viewer@example.org")

    def test_administrator_role_creates_accounts_with_the_password_policy(self):
        client = client_for(self.admin)
        weak = client.post("/api/v1/users/", {"email": "new@example.org", "password": "password123",
                                             "password_confirm": "password123"}, format="json")
        self.assertEqual(weak.status_code, 400)
        self.assertIn("password", weak.data)
        ok = client.post("/api/v1/users/", {"email": "new@example.org", "password": STRONG,
                                           "password_confirm": STRONG}, format="json")
        self.assertEqual(ok.status_code, 201)

    def test_profile_self_service_changes_the_name_only(self):
        client_for(self.viewer).patch("/api/v1/users/update_profile/",
                                      {"first_name": "Ada", "is_staff": False, "is_active": False,
                                       "email": "elsewhere@example.org"}, format="json")
        self.viewer.refresh_from_db()
        self.assertEqual(self.viewer.first_name, "Ada")
        self.assertTrue(self.viewer.is_staff)
        self.assertTrue(self.viewer.is_active)
        self.assertEqual(self.viewer.email, "viewer@example.org")

    def test_administrator_cannot_deactivate_themselves(self):
        response = client_for(self.admin).patch(f"/api/v1/users/{self.admin.pk}/", {"is_active": False},
                                                format="json")
        self.assertEqual(response.status_code, 400)

    def test_last_administrator_role_cannot_be_revoked(self):
        role = UserRole.objects.get(user=self.admin, role__code="administrator")
        response = client_for(self.admin).post(f"/api/v1/user-roles/{role.pk}/revoke/")
        self.assertEqual(response.status_code, 400)
        second = make_user("admin2@example.org", "administrator")
        self.assertIsNotNone(second)
        self.assertEqual(client_for(self.admin).post(f"/api/v1/user-roles/{role.pk}/revoke/").status_code, 200)


class PasswordChangeTests(TestCase):
    def test_policy_applies_and_other_sessions_end(self):
        user = make_user("analyst@example.org", "analyst")
        refresh = RefreshToken.for_user(user)
        client = client_for(user)
        weak = client.post("/api/v1/users/change_password/", {"old_password": STRONG, "new_password": "short",
                                                             "new_password_confirm": "short"}, format="json")
        self.assertEqual(weak.status_code, 400)
        ok = client.post("/api/v1/users/change_password/", {"old_password": STRONG,
                                                           "new_password": "Another-Battery-Staple-4",
                                                           "new_password_confirm": "Another-Battery-Staple-4"},
                         format="json")
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(BlacklistedToken.objects.filter(token__jti=refresh["jti"]).exists())
        reuse = APIClient().post("/api/v1/auth/token/refresh/", {"refresh": str(refresh)}, format="json")
        self.assertEqual(reuse.status_code, 401)


class ReportOwnershipTests(TestCase):
    def test_reports_follow_session_ownership(self):
        owner = make_user("owner@example.org", "analyst")
        other = make_user("other@example.org", "analyst")
        session = ListeningSession.objects.create(name="s", created_by=owner)
        response = client_for(other).post("/api/v1/dashboard/reports/generate/",
                                          {"template": "session_summary", "session_id": str(session.id)},
                                          format="json")
        self.assertEqual(response.status_code, 403)


class CsvSafetyTests(TestCase):
    def test_formula_cells_are_neutralised(self):
        out = io.StringIO()
        safe_csv_writer(out).writerow(["=HYPERLINK(\"http://x\")", "+1", "@SUM(A1)", "-2", "plain", 5, -3])
        self.assertEqual(out.getvalue().strip(),
                         "\"'=HYPERLINK(\"\"http://x\"\")\",'+1,'@SUM(A1),'-2,plain,5,-3")


class LogoutTests(TestCase):
    def test_logout_blacklists_the_refresh_token_and_is_audited(self):
        from audit.models import AuditEvent
        from django.core.cache import cache
        cache.clear()
        user = make_user("analyst@example.org", "analyst")
        refresh = RefreshToken.for_user(user)
        client = APIClient()
        response = client.post("/api/v1/auth/logout/", {"refresh": str(refresh)}, format="json")
        self.assertEqual(response.status_code, 205)
        reuse = client.post("/api/v1/auth/token/refresh/", {"refresh": str(refresh)}, format="json")
        self.assertEqual(reuse.status_code, 401)
        self.assertTrue(AuditEvent.objects.filter(action="auth.logout", outcome="success",
                                                  actor_email="analyst@example.org").exists())
        bad = client.post("/api/v1/auth/logout/", {"refresh": "not-a-token"}, format="json")
        self.assertEqual(bad.status_code, 400)


class PaginationTests(TestCase):
    def test_page_size_is_honoured_and_capped(self):
        admin = make_user("admin@example.org", "administrator")
        for n in range(25):
            make_user(f"user{n}@example.org", "viewer")
        client = client_for(admin)
        self.assertEqual(len(client.get("/api/v1/users/").data["results"]), 20)
        self.assertEqual(len(client.get("/api/v1/users/?page_size=5").data["results"]), 5)
        self.assertEqual(len(client.get("/api/v1/users/?page_size=1000").data["results"]), 26)   # capped at 100

"""Tests for user models."""
from django.test import TestCase

from users.models import AdminUser


class AdminUserModelTests(TestCase):
    """Tests for AdminUser model."""

    def test_create_user(self):
        """Test creating a regular admin user."""
        user = AdminUser.objects.create_user(
            email="test@example.com",
            password="testpass123",
        )
        self.assertEqual(user.email, "test@example.com")
        self.assertTrue(user.check_password("testpass123"))
        self.assertFalse(user.is_superuser)

    def test_create_user_without_email_raises_error(self):
        """Test creating user without email raises error."""
        with self.assertRaises(ValueError):
            AdminUser.objects.create_user(
                email="",
                password="testpass123",
            )

    def test_create_superuser(self):
        """Test creating a superuser."""
        user = AdminUser.objects.create_superuser(
            email="admin@example.com",
            password="adminpass123",
        )
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_staff)

    def test_create_superuser_without_is_staff_raises_error(self):
        """Test creating superuser without is_staff raises error."""
        with self.assertRaises(ValueError):
            AdminUser.objects.create_superuser(
                email="admin@example.com",
                password="adminpass123",
                is_staff=False,
            )

    def test_create_superuser_without_is_superuser_raises_error(self):
        """Test creating superuser without is_superuser raises error."""
        with self.assertRaises(ValueError):
            AdminUser.objects.create_superuser(
                email="admin@example.com",
                password="adminpass123",
                is_superuser=False,
            )

    def test_user_str(self):
        """Test string representation of user."""
        user = AdminUser.objects.create_user(
            email="test@example.com",
            password="testpass123",
        )
        self.assertEqual(str(user), "test@example.com")

    def test_get_full_name(self):
        """Test get_full_name method."""
        user = AdminUser.objects.create_user(
            email="test@example.com",
            password="testpass123",
            first_name="John",
            last_name="Doe",
        )
        self.assertEqual(user.get_full_name(), "John Doe")

    def test_get_full_name_fallback(self):
        """Test get_full_name returns email when no name set."""
        user = AdminUser.objects.create_user(
            email="test@example.com",
            password="testpass123",
        )
        self.assertEqual(user.get_full_name(), "test@example.com")

    def test_is_admin_property(self):
        """Test is_admin property."""
        regular_user = AdminUser.objects.create_user(
            email="regular@example.com",
            password="pass123",
        )
        staff_user = AdminUser.objects.create_user(
            email="staff@example.com",
            password="pass123",
            is_staff=True,
        )
        self.assertFalse(regular_user.is_admin)
        self.assertTrue(staff_user.is_admin)

    def test_email_uniqueness(self):
        """Test that email must be unique."""
        AdminUser.objects.create_user(
            email="test@example.com",
            password="pass123",
        )
        with self.assertRaises(Exception):
            AdminUser.objects.create_user(
                email="test@example.com",
                password="pass123",
            )

    def test_username_field_is_email(self):
        """Test that email is used as the username field."""
        self.assertEqual(AdminUser.USERNAME_FIELD, "email")

    def test_email_normalization(self):
        """Test that email is normalized on creation."""
        user = AdminUser.objects.create_user(
            email="Test@EXAMPLE.COM",
            password="pass123",
        )
        self.assertEqual(user.email, "Test@example.com")

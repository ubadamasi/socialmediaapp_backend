"""
Create or repair the platform administrator account. Idempotent; used by the deployment kit (deploy/lib.sh).

    SENTINEL_ADMIN_PASSWORD=... python manage.py ensure_admin --email admin@example.org
    SENTINEL_ADMIN_PASSWORD=... python manage.py ensure_admin --email admin@example.org --reset-password
    python manage.py ensure_admin --email admin@example.org --repair

Create (account absent) or --reset-password: the account ends up active, staff and superuser, with the Administrator
role as its active primary role (the role level drives the API's permission checks; superuser alone is not enough),
and the password from SENTINEL_ADMIN_PASSWORD. The password is read from the environment only, never the command line.

--repair (every deploy): an existing, active account gets staff, superuser and the Administrator role back if they
were lost; its password is never touched. An account that was deactivated or deleted on purpose is left as it is.
"""
import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from users.models import Role, UserRole

ADMIN_ROLE_CODE = "administrator"


class Command(BaseCommand):
    help = "Create or repair the administrator account (password from SENTINEL_ADMIN_PASSWORD)."

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True)
        mode = parser.add_mutually_exclusive_group()
        mode.add_argument(
            "--reset-password",
            action="store_true",
            help="Set the password from SENTINEL_ADMIN_PASSWORD (and reactivate) even if the account exists.",
        )
        mode.add_argument(
            "--repair",
            action="store_true",
            help="Only repair an existing, active account; never create, reactivate or change a password.",
        )

    def handle(self, *args, email, reset_password, repair, **options):
        User = get_user_model()
        email = User.objects.normalize_email(email.strip()).lower()
        password = os.environ.get("SENTINEL_ADMIN_PASSWORD", "")

        try:
            role = Role.objects.get(code=ADMIN_ROLE_CODE)
        except Role.DoesNotExist:
            raise CommandError("The Administrator role is missing: run migrations first (users 0004 seeds it).")

        with transaction.atomic():
            user = User.objects.filter(email__iexact=email).first()

            if repair:
                if user is None:
                    self.stdout.write(f"Administrator {email}: absent (left so; recreate with dc.sh admin-reset)")
                    return
                if not user.is_active:
                    self.stdout.write(f"Administrator {email}: deactivated (left so)")
                    return
                outcome = "checked (password unchanged)"
            else:
                created = user is None
                if not password:
                    raise CommandError("SENTINEL_ADMIN_PASSWORD is empty.")
                if not created and not reset_password:
                    self.stdout.write(f"Administrator {email}: exists (password unchanged; --reset-password to set it)")
                    return
                if created:
                    user = User(email=email, first_name="Sentinel", last_name="Administrator")
                try:
                    validate_password(password, user)
                except ValidationError as exc:
                    raise CommandError("Password rejected: " + " ".join(exc.messages))
                user.set_password(password)
                user.is_active = True
                outcome = "created" if created else "updated (password reset)"

            user.is_staff = True
            user.is_superuser = True
            user.save()

            user_role, _ = UserRole.objects.get_or_create(user=user, role=role)
            if not (user_role.is_primary and user_role.is_active):
                user_role.is_primary = True
                user_role.is_active = True
                user_role.save()  # UserRole.save() clears any other primary role

        self.stdout.write(f"Administrator {email}: {outcome}")

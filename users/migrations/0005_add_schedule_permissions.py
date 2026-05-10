"""
Data migration to grant schedule_flow / cancel_schedule permissions to
Operator and Administrator roles under the flows module.

Mirrors the seeding pattern in 0004_create_default_roles.py.
"""
from django.db import migrations


SCHEDULE_ACTIONS = ["schedule_flow", "cancel_schedule"]
TARGET_ROLE_CODES = ["operator", "administrator"]


def add_schedule_actions(apps, schema_editor):
    Role = apps.get_model("users", "Role")
    ModulePermission = apps.get_model("users", "ModulePermission")

    for role_code in TARGET_ROLE_CODES:
        try:
            role = Role.objects.get(code=role_code)
        except Role.DoesNotExist:
            continue

        perm, _ = ModulePermission.objects.get_or_create(
            role=role,
            module="flows",
            defaults={"actions": []},
        )
        actions = list(perm.actions or [])
        changed = False
        for action in SCHEDULE_ACTIONS:
            if action not in actions:
                actions.append(action)
                changed = True
        if changed:
            perm.actions = actions
            perm.save(update_fields=["actions", "updated_at"])


def remove_schedule_actions(apps, schema_editor):
    Role = apps.get_model("users", "Role")
    ModulePermission = apps.get_model("users", "ModulePermission")

    for role_code in TARGET_ROLE_CODES:
        try:
            role = Role.objects.get(code=role_code)
        except Role.DoesNotExist:
            continue

        perm = ModulePermission.objects.filter(role=role, module="flows").first()
        if not perm:
            continue
        actions = [a for a in (perm.actions or []) if a not in SCHEDULE_ACTIONS]
        perm.actions = actions
        perm.save(update_fields=["actions", "updated_at"])


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0004_create_default_roles"),
    ]

    operations = [
        migrations.RunPython(add_schedule_actions, remove_schedule_actions),
    ]

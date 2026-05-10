"""
Data migration that grants `alerts` module permissions to all four roles.

Mirrors the seeding pattern in 0004_create_default_roles.py and
0005_add_schedule_permissions.py.
"""
from django.db import migrations


ROLE_ADDITIONS = {
    "viewer": ["view"],
    "analyst": ["view", "acknowledge_alert", "resolve_alert", "dismiss_alert"],
    "operator": [
        "view",
        "acknowledge_alert",
        "resolve_alert",
        "dismiss_alert",
        "manage_watchlist",
    ],
    "administrator": [
        "view",
        "acknowledge_alert",
        "resolve_alert",
        "dismiss_alert",
        "manage_watchlist",
    ],
}


def add_alert_permissions(apps, schema_editor):
    Role = apps.get_model("users", "Role")
    ModulePermission = apps.get_model("users", "ModulePermission")

    for role_code, actions_to_add in ROLE_ADDITIONS.items():
        try:
            role = Role.objects.get(code=role_code)
        except Role.DoesNotExist:
            continue

        perm, _ = ModulePermission.objects.get_or_create(
            role=role,
            module="alerts",
            defaults={"actions": []},
        )
        actions = list(perm.actions or [])
        changed = False
        for a in actions_to_add:
            if a not in actions:
                actions.append(a)
                changed = True
        if changed:
            perm.actions = actions
            perm.save(update_fields=["actions", "updated_at"])


def remove_alert_permissions(apps, schema_editor):
    Role = apps.get_model("users", "Role")
    ModulePermission = apps.get_model("users", "ModulePermission")

    ModulePermission.objects.filter(
        module="alerts",
        role__code__in=list(ROLE_ADDITIONS),
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0005_add_schedule_permissions"),
    ]

    operations = [
        migrations.RunPython(add_alert_permissions, remove_alert_permissions),
    ]

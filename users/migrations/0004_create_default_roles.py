"""
Data migration to create default roles and assign to existing users.
"""
from django.db import migrations


# Permission matrix based on the plan
ROLE_PERMISSIONS = {
    "viewer": {
        "signals": ["view"],
        "listening": ["view"],
        "flows": ["view"],
        "analysis": ["view"],
        "enrichment": ["view"],
        "reporting": ["view"],
    },
    "analyst": {
        "signals": ["view", "enrich"],
        "listening": ["view"],
        "flows": ["view"],
        "analysis": ["view"],
        "enrichment": ["view", "enrich"],
        "reporting": ["view", "generate_report", "export", "download"],
    },
    "operator": {
        "signals": ["view", "create", "edit", "archive", "activate", "enrich"],
        "listening": ["view", "create", "edit"],
        "flows": ["view", "initiate_flow", "cancel_flow"],
        "analysis": ["view", "create", "edit"],
        "enrichment": ["view", "enrich"],
        "reporting": ["view", "generate_report", "export", "download"],
    },
    "administrator": {
        "users": ["view", "create", "edit", "delete", "manage_users"],
        "signals": ["view", "create", "edit", "delete", "archive", "activate", "enrich"],
        "listening": ["view", "create", "edit", "delete"],
        "flows": ["view", "initiate_flow", "cancel_flow"],
        "analysis": ["view", "create", "edit", "delete"],
        "enrichment": ["view", "enrich"],
        "reporting": ["view", "generate_report", "export", "download"],
        "system": ["view_system"],
    },
}


def create_default_roles(apps, schema_editor):
    """Create the 4 default roles with their permissions."""
    Role = apps.get_model('users', 'Role')
    ModulePermission = apps.get_model('users', 'ModulePermission')
    AdminUser = apps.get_model('users', 'AdminUser')
    UserRole = apps.get_model('users', 'UserRole')

    # Create roles
    roles_data = [
        {
            "name": "Viewer",
            "code": "viewer",
            "level": 10,
            "description": "Read-only access to signals, posts, articles, and analytics",
        },
        {
            "name": "Analyst",
            "code": "analyst",
            "level": 20,
            "description": "Viewer permissions plus report generation, enrichment triggers, and data export",
        },
        {
            "name": "Operator",
            "code": "operator",
            "level": 30,
            "description": "Analyst permissions plus flow initiation/cancellation, signal management, and session management",
        },
        {
            "name": "Administrator",
            "code": "administrator",
            "level": 40,
            "description": "Full access including user management and system settings",
        },
    ]

    created_roles = {}
    for role_data in roles_data:
        role, _ = Role.objects.get_or_create(
            code=role_data["code"],
            defaults={
                "name": role_data["name"],
                "level": role_data["level"],
                "description": role_data["description"],
                "is_active": True,
            }
        )
        created_roles[role_data["code"]] = role

    # Create permissions for each role
    for role_code, permissions in ROLE_PERMISSIONS.items():
        role = created_roles[role_code]
        for module, actions in permissions.items():
            ModulePermission.objects.get_or_create(
                role=role,
                module=module,
                defaults={"actions": actions}
            )

    # Assign roles to existing users
    # is_superuser=True -> Administrator
    # is_staff=True (not superuser) -> Operator
    # Others -> Viewer
    admin_role = created_roles["administrator"]
    operator_role = created_roles["operator"]
    viewer_role = created_roles["viewer"]

    for user in AdminUser.objects.all():
        if user.is_superuser:
            role = admin_role
        elif user.is_staff:
            role = operator_role
        else:
            role = viewer_role

        UserRole.objects.get_or_create(
            user=user,
            role=role,
            defaults={
                "is_primary": True,
                "is_active": True,
            }
        )


def remove_default_roles(apps, schema_editor):
    """Remove default roles (reverse migration)."""
    Role = apps.get_model('users', 'Role')
    Role.objects.filter(code__in=["viewer", "analyst", "operator", "administrator"]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0003_role_modulepermission_userrole'),
    ]

    operations = [
        migrations.RunPython(create_default_roles, remove_default_roles),
    ]

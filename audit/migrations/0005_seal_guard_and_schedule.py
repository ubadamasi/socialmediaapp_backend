"""
The audit seals' protection and schedule:
  - PostgreSQL: a trigger refuses any UPDATE, DELETE or TRUNCATE of audit_seals (seals are small and kept for good);
  - Django-Q2: "Audit seal" runs audit.tasks.seal_pending_events every 10 minutes.
"""
from datetime import datetime, timedelta, timezone

from django.db import migrations

NAME = "Audit seal"
FUNC = "audit.tasks.seal_pending_events"

CREATE = r"""
CREATE OR REPLACE FUNCTION audit_seals_guard() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION 'audit_seals is append-only: % refused', TG_OP;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS audit_seals_guard ON audit_seals;
CREATE TRIGGER audit_seals_guard BEFORE UPDATE OR DELETE ON audit_seals
  FOR EACH ROW EXECUTE FUNCTION audit_seals_guard();
DROP TRIGGER IF EXISTS audit_seals_no_truncate ON audit_seals;
CREATE TRIGGER audit_seals_no_truncate BEFORE TRUNCATE ON audit_seals
  FOR EACH STATEMENT EXECUTE FUNCTION audit_seals_guard();
"""

DROP = r"""
DROP TRIGGER IF EXISTS audit_seals_no_truncate ON audit_seals;
DROP TRIGGER IF EXISTS audit_seals_guard ON audit_seals;
DROP FUNCTION IF EXISTS audit_seals_guard();
"""


# params=None: sent as-is, so the "%" in the RAISE message is not read as a query placeholder.
def create_guard(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(CREATE, params=None)


def drop_guard(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(DROP, params=None)


def add_schedule(apps, schema_editor):
    apps.get_model("django_q", "Schedule").objects.get_or_create(
        name=NAME,
        defaults={"func": FUNC, "schedule_type": "I", "minutes": 10, "repeats": -1,
                  "next_run": datetime.now(timezone.utc) + timedelta(minutes=10)},
    )


def remove_schedule(apps, schema_editor):
    apps.get_model("django_q", "Schedule").objects.filter(name=NAME, func=FUNC).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("audit", "0004_auditseal"),
        ("django_q", "0018_task_success_index"),
    ]
    operations = [
        migrations.RunPython(create_guard, drop_guard),
        migrations.RunPython(add_schedule, remove_schedule),
    ]

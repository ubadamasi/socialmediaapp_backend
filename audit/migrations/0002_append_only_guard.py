"""
PostgreSQL guard for the audit trail, so the 12-month retention holds even if application code tried otherwise:
  - UPDATE refused, except detaching a deleted user (ON DELETE SET NULL) with every other column unchanged;
  - DELETE refused for rows younger than 365 days (the retention purge deletes only older rows);
  - TRUNCATE refused.
Other databases (SQLite in tests and development) get no trigger; the model enforces append-only there.
"""
from django.db import migrations

CREATE = r"""
CREATE OR REPLACE FUNCTION audit_events_guard() RETURNS trigger AS $$
BEGIN
  IF TG_OP = 'UPDATE' THEN
    IF NEW.actor_id IS NULL AND OLD.actor_id IS NOT NULL
       AND (NEW.id, NEW.occurred_at, NEW.actor_email, NEW.action, NEW.outcome, NEW.method, NEW.path,
            NEW.status_code, NEW.target_type, NEW.target_id, NEW.ip_address, NEW.user_agent, NEW.details)
           IS NOT DISTINCT FROM
           (OLD.id, OLD.occurred_at, OLD.actor_email, OLD.action, OLD.outcome, OLD.method, OLD.path,
            OLD.status_code, OLD.target_type, OLD.target_id, OLD.ip_address, OLD.user_agent, OLD.details) THEN
      RETURN NEW;
    END IF;
    RAISE EXCEPTION 'audit_events is append-only: UPDATE refused';
  END IF;
  IF OLD.occurred_at > now() - interval '365 days' THEN
    RAISE EXCEPTION 'audit_events rows are kept at least 12 months: DELETE of a row from % refused', OLD.occurred_at;
  END IF;
  RETURN OLD;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS audit_events_guard ON audit_events;
CREATE TRIGGER audit_events_guard BEFORE UPDATE OR DELETE ON audit_events
  FOR EACH ROW EXECUTE FUNCTION audit_events_guard();

CREATE OR REPLACE FUNCTION audit_events_no_truncate() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION 'audit_events cannot be truncated';
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS audit_events_no_truncate ON audit_events;
CREATE TRIGGER audit_events_no_truncate BEFORE TRUNCATE ON audit_events
  FOR EACH STATEMENT EXECUTE FUNCTION audit_events_no_truncate();
"""

DROP = r"""
DROP TRIGGER IF EXISTS audit_events_no_truncate ON audit_events;
DROP FUNCTION IF EXISTS audit_events_no_truncate();
DROP TRIGGER IF EXISTS audit_events_guard ON audit_events;
DROP FUNCTION IF EXISTS audit_events_guard();
"""


# params=None: sent as-is, so the "%" in the RAISE message is not read as a query placeholder.
def create_guard(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(CREATE, params=None)


def drop_guard(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(DROP, params=None)


class Migration(migrations.Migration):
    dependencies = [("audit", "0001_initial")]
    operations = [migrations.RunPython(create_guard, drop_guard)]

"""The daily audit retention purge (audit.tasks.purge_expired_events), as a Django-Q2 schedule at 02:30 UTC."""
from datetime import datetime, time, timedelta, timezone

from django.db import migrations

NAME = "Audit retention purge"
FUNC = "audit.tasks.purge_expired_events"


def add_schedule(apps, schema_editor):
    Schedule = apps.get_model("django_q", "Schedule")
    tomorrow = datetime.now(timezone.utc).date() + timedelta(days=1)
    Schedule.objects.get_or_create(
        name=NAME,
        defaults={
            "func": FUNC,
            "schedule_type": "D",
            "repeats": -1,
            "next_run": datetime.combine(tomorrow, time(2, 30), tzinfo=timezone.utc),
        },
    )


def remove_schedule(apps, schema_editor):
    apps.get_model("django_q", "Schedule").objects.filter(name=NAME, func=FUNC).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("audit", "0002_append_only_guard"),
        ("django_q", "0018_task_success_index"),
    ]
    operations = [migrations.RunPython(add_schedule, remove_schedule)]

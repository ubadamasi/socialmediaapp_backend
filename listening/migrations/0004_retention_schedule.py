"""The daily retention purge of collected data (listening.retention), as a Django-Q2 schedule at 03:00 UTC.
It deletes nothing until DATA_RETENTION_DAYS is set."""
from datetime import datetime, time, timedelta, timezone

from django.db import migrations

NAME = "Collected data retention purge"
FUNC = "listening.retention.purge_expired_collections"


def add_schedule(apps, schema_editor):
    Schedule = apps.get_model("django_q", "Schedule")
    tomorrow = datetime.now(timezone.utc).date() + timedelta(days=1)
    Schedule.objects.get_or_create(
        name=NAME,
        defaults={
            "func": FUNC,
            "schedule_type": "D",
            "repeats": -1,
            "next_run": datetime.combine(tomorrow, time(3, 0), tzinfo=timezone.utc),
        },
    )


def remove_schedule(apps, schema_editor):
    apps.get_model("django_q", "Schedule").objects.filter(name=NAME, func=FUNC).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("listening", "0003_authorsuppression"),
        ("django_q", "0018_task_success_index"),
    ]
    operations = [migrations.RunPython(add_schedule, remove_schedule)]

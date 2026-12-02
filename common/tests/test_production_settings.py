"""
Production settings refuse a BeeSoft Social API URL over plain http (the client key travels with every request),
except for hosts that never leave the machine or its Docker network.
"""
import os
import subprocess
import sys
from pathlib import Path

from django.test import SimpleTestCase

ROOT = Path(__file__).resolve().parents[2]
PROBE = """
from django.core.exceptions import ImproperlyConfigured
try:
    import project_sentinel.settings.production
    print("accepted")
except ImproperlyConfigured:
    print("refused")
"""


def production_settings(url: str) -> str:
    env = {**os.environ, "DJANGO_SETTINGS_MODULE": "project_sentinel.settings.production",
           "DJANGO_SECRET_KEY": "test", "FIELD_ENCRYPTION_KEY": "test", "SENTINEL_HOSTNAME": "sentinel.example",
           "SENTINEL_DB_PASSWORD": "test", "BEESOFT_SOCIAL_API_URL": url, "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run([sys.executable, "-c", PROBE], cwd=ROOT, env=env, capture_output=True, text=True,
                          timeout=60)
    return done.stdout.strip().splitlines()[-1] if done.stdout.strip() else done.stderr[-500:]


class SocialApiUrlTests(SimpleTestCase):
    def test_https_and_local_hosts_are_accepted(self):
        for url in ("", "https://social-api.beesoft.com.ng", "http://beesoft-social-api:8080", "http://bsa2:8080",
                    "http://127.0.0.1:8088", "http://localhost:8088", "http://host.docker.internal:8088"):
            self.assertEqual(production_settings(url), "accepted", url)

    def test_plain_http_to_other_hosts_is_refused(self):
        for url in ("http://social-api.beesoft.com.ng", "http://10.0.0.5:8080", "ftp://social-api", "https://",
                    # single labels a resolver reads as an IPv4 address (decimal, hex, octal)
                    "http://167772161:8080", "http://0x0a000001:8080", "http://0X0A000001:8080", "http://2130706433",
                    "http://017700000001", "http://0x:8080"):
            self.assertEqual(production_settings(url), "refused", url)

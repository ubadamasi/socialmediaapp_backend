"""Admin configuration for reporting app.

The reporting app doesn't have its own models - it aggregates data
from other apps. No admin registrations needed.
"""

from django.contrib import admin

# No models to register - reporting uses data from other apps

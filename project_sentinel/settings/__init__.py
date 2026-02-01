"""
Project Sentinel Settings Package.

Import the appropriate settings module based on environment.
Default to development settings.
"""
import os

environment = os.environ.get('DJANGO_SETTINGS_MODULE', 'project_sentinel.settings.development')

if 'development' in environment:
    from .development import *
elif 'testing' in environment:
    from .testing import *
elif 'production' in environment:
    from .production import *
else:
    from .development import *

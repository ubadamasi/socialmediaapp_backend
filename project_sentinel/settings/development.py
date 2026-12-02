"""
Development settings for Project Sentinel.
"""
from .base import *

DEBUG = True

# Allow all hosts in development
ALLOWED_HOSTS = ['*']

# Add browsable API renderer in development
REST_FRAMEWORK['DEFAULT_RENDERER_CLASSES'] = [
    'rest_framework.renderers.JSONRenderer',
    'rest_framework.renderers.BrowsableAPIRenderer',
]

# Add SessionAuthentication for browsable API login
REST_FRAMEWORK['DEFAULT_AUTHENTICATION_CLASSES'] = [
    'rest_framework.authentication.SessionAuthentication',
    'rest_framework_simplejwt.authentication.JWTAuthentication',
]

# CORS - Allow all origins in development
CORS_ALLOW_ALL_ORIGINS = True

# Development logging
LOGGING['root']['level'] = 'DEBUG'
LOGGING['loggers']['sentinel']['level'] = 'DEBUG'

# Django-Q2 - Synchronous execution for easier debugging
Q_CLUSTER['sync'] = config('Q_CLUSTER_SYNC', default=False, cast=bool)

# `manage.py test`: the tests provoke failures on purpose (refused keys, unreadable AI answers); keep their log lines out
# of the test output, so that only the result shows (assertLogs still sees them).
import sys  # noqa: E402

if len(sys.argv) > 1 and sys.argv[1] == 'test':
    LOGGING['root']['level'] = 'CRITICAL'
    for _logger in LOGGING['loggers'].values():
        _logger['level'] = 'CRITICAL'

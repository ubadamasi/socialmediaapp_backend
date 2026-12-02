"""
Testing settings for Project Sentinel.
"""
from .base import *

DEBUG = False

# Use a separate test database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'test_db.sqlite3',
    }
}

# Faster password hashing for tests
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Tests never reach a real BeeSoft Social API: they answer through integrations.testing.fake_social_api.
BEESOFT_SOCIAL_API_URL = ''
BEESOFT_SOCIAL_API_KEY = ''

# Django-Q2 - Synchronous execution for tests
Q_CLUSTER['sync'] = True

# Disable logging during tests
LOGGING = {
    'version': 1,
    'disable_existing_loggers': True,
    'handlers': {
        'null': {
            'class': 'logging.NullHandler',
        },
    },
    'root': {
        'handlers': ['null'],
        'level': 'CRITICAL',
    },
}

# Use dummy cache for tests
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.dummy.DummyCache',
    }
}

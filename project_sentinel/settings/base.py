"""
Base settings for Project Sentinel.

These settings are shared across all environments.
"""
import sys
from datetime import timedelta
from pathlib import Path

from decouple import config, Csv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Security
SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-me-in-production')
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1', cast=Csv())

# Application definition
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',  # makes BLACKLIST_AFTER_ROTATION (SIMPLE_JWT below) take effect
    'corsheaders',
    'django_filters',
    'django_q',
    'anymail',
]

LOCAL_APPS = [
    'common',
    'core',
    'users',
    'integrations',
    'signals',
    'listening',
    'analysis',
    'enrichment',
    'flows',
    'reporting',
    'system',
    'alerts',
    'audit',
    'mfa',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'common.middleware.RejectNulCharactersMiddleware',  # %00 in a query: 400 (PostgreSQL text cannot hold it)
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'audit.middleware.AuditMiddleware',  # last: sees the user DRF authenticated and the response status
]

ROOT_URLCONF = 'project_sentinel.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'project_sentinel.wsgi.application'
ASGI_APPLICATION = 'project_sentinel.asgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Custom User Model
AUTH_USER_MODEL = 'users.AdminUser'

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 12}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Django REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_PAGINATION_CLASS': 'common.pagination.StandardPagination',   # ?page_size= up to 100
    # Malformed lookup values (a UUID filter given "abc") are answered with 400, not 500 (common.api_errors)
    'EXCEPTION_HANDLER': 'common.api_errors.api_exception_handler',
    'PAGE_SIZE': 20,
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
}

# JWT Settings
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(
        hours=config('JWT_ACCESS_TOKEN_LIFETIME_HOURS', default=1, cast=int)
    ),
    'REFRESH_TOKEN_LIFETIME': timedelta(
        days=config('JWT_REFRESH_TOKEN_LIFETIME_DAYS', default=1, cast=int)
    ),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
}

# CORS Settings
CORS_ALLOWED_ORIGINS = config(
    'CORS_ALLOWED_ORIGINS',
    default='http://localhost:3000,http://127.0.0.1:3000',
    cast=Csv()
)
CORS_ALLOW_CREDENTIALS = True

# Django-Q2 Settings (ORM Broker for SQLite)
Q_CLUSTER = {
    'name': 'sentinel',
    'workers': config('Q_CLUSTER_WORKERS', default=4, cast=int),
    'recycle': 500,
    'timeout': config('Q_CLUSTER_TIMEOUT', default=3600, cast=int),
    'retry': config('Q_CLUSTER_RETRY', default=4200, cast=int),
    'queue_limit': 50,
    'bulk': 10,
    'orm': 'default',
}

# Email — delivered via Resend through the django-anymail backend.
# Default to the console backend so local development without a Resend
# API key still works (emails are printed to stdout). To send real mail,
# set EMAIL_BACKEND=anymail.backends.resend.EmailBackend in the env.
EMAIL_BACKEND = config(
    'EMAIL_BACKEND',
    default='django.core.mail.backends.console.EmailBackend',
)
ANYMAIL = {
    'RESEND_API_KEY': config('RESEND_API_KEY', default=''),
}
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='Sentinel Alerts <onboarding@resend.dev>')

# Alert notifications — global fallback recipient list for AI-detected
# flags and watchlists without their own override.
ALERT_NOTIFICATION_EMAILS = config(
    'ALERT_NOTIFICATION_EMAILS', default='', cast=Csv()
)

# BeeSoft Social API: the one external service for news, social search, AI analysis and scraping (integrations/).
# One URL and one client key per deployment. Unset, the console still runs, the flow steps that need the service
# fail with a clear error and the system status reports it as unconfigured.
BEESOFT_SOCIAL_API_URL = config('BEESOFT_SOCIAL_API_URL', default='')
BEESOFT_SOCIAL_API_KEY = config('BEESOFT_SOCIAL_API_KEY', default='')
# Seconds to wait for an answer: the service's own time budget for the call plus 30 s, so the service always answers
# (with its own error if need be) first. Tied to the service's contract: change them only together with it.
BEESOFT_SOCIAL_API_TIMEOUT = config('BEESOFT_SOCIAL_API_TIMEOUT', default=75, cast=int)  # news and social search
BEESOFT_SOCIAL_API_AI_TIMEOUT = config('BEESOFT_SOCIAL_API_AI_TIMEOUT', default=330, cast=int)
BEESOFT_SOCIAL_API_SCRAPING_TIMEOUT = config('BEESOFT_SOCIAL_API_SCRAPING_TIMEOUT', default=210, cast=int)
# The AI model, as one of the service's model aliases (e.g. bsa-ai-1). First match wins: evaluate_ai --model, the
# task's own setting, SENTINEL_AI_MODEL; all empty: the service's default for this deployment. A pin keeps the model
# under this deployment's control (see the AI evaluation before changing it).
SENTINEL_AI_MODEL = config('SENTINEL_AI_MODEL', default='')
SENTINEL_AI_DISCOVERY_MODEL = config('SENTINEL_AI_DISCOVERY_MODEL', default='')
SENTINEL_AI_SENTIMENT_MODEL = config('SENTINEL_AI_SENTIMENT_MODEL', default='')
SENTINEL_AI_NARRATIVE_MODEL = config('SENTINEL_AI_NARRATIVE_MODEL', default='')
# `manage.py test` never reaches a real service, whatever .env holds: tests answer through integrations.testing.
if len(sys.argv) > 1 and sys.argv[1] == 'test':
    BEESOFT_SOCIAL_API_URL = ''
    BEESOFT_SOCIAL_API_KEY = ''

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'sentinel': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}

# Audit trail (audit app): events are kept this many days; the purge never goes below 366 (12 months).
AUDIT_RETENTION_DAYS = config('AUDIT_RETENTION_DAYS', default=400, cast=int)

# Two-step sign-in (mfa app): required for every superuser and every user whose role level is at least this
# (40 = Administrator); others may enrol by choice. The issuer is the name shown in authenticator apps.
MFA_REQUIRED_ROLE_LEVEL = config('MFA_REQUIRED_ROLE_LEVEL', default=40, cast=int)
MFA_ISSUER = config('MFA_ISSUER', default='NITDA-SMTAP')

# Key for secrets encrypted in the database (common.crypto). Empty: derived from SECRET_KEY (development and
# tests only; production requires it, and it must never change once MFA secrets exist).
FIELD_ENCRYPTION_KEY = config('FIELD_ENCRYPTION_KEY', default='')

# Rate limits for sign-in and its second step, per client (DRF ScopedRateThrottle on those views).
REST_FRAMEWORK['DEFAULT_THROTTLE_RATES'] = {
    'auth': config('SENTINEL_AUTH_RATE', default='10/min'),
    'mfa': config('SENTINEL_MFA_RATE', default='10/min'),
}

# Seconds the dashboard and analytics aggregates are kept (reporting.aggregators.cached_aggregate); 0 = no caching
# (development and tests); production: 60.
DASHBOARD_CACHE_SECONDS = config('DASHBOARD_CACHE_SECONDS', default=0, cast=int)

# Author profiling (the flows' enrichment step: profiles, follower counts and threads of the authors found, scraped
# through the BeeSoft Social API) is high-risk processing under the NDPA 2023, so it is off platform-wide until the
# NITDA Data Protection Officer approves it in the DPIA. When off, flows skip the step whatever their own
# configuration says.
ENRICHMENT_ENABLED = config('ENRICHMENT_ENABLED', default=False, cast=bool)

# Retention of collected data (listening.retention): sessions, posts, articles, reports and alerts older than this
# many days are deleted daily. 0 keeps everything, until the NITDA Data Protection Officer sets the period.
DATA_RETENTION_DAYS = config('DATA_RETENTION_DAYS', default=0, cast=int)


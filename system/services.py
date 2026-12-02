"""
Services for system monitoring.

Provides system metrics collection and service health checks.
"""
import logging
import re
import time
from datetime import datetime, timedelta
from typing import Any

import psutil
from django.conf import settings
from django.db import connection
from django.utils import timezone

logger = logging.getLogger(__name__)

# The BeeSoft Social API's capabilities (GET /v1/status), the states in which calls work ("unknown": no call yet since
# the service started), and the capabilities the flows can do without (scraping: the optional enrichment step).
SOCIAL_API_CAPABILITIES = ("news", "social", "ai", "scraping")
SOCIAL_API_WORKING_STATES = ("ok", "unknown")
_STATE_RE = re.compile(r"[a-z_]{1,20}")
_VERSION_RE = re.compile(r"[A-Za-z0-9._+-]{1,40}")


class SystemMetricsService:
    """Service for collecting system metrics."""

    @staticmethod
    def get_cpu_metrics() -> dict[str, Any]:
        """Get CPU usage metrics."""
        return {
            "usage_percent": psutil.cpu_percent(interval=0.1),
            "cores": psutil.cpu_count(),
            "cores_physical": psutil.cpu_count(logical=False),
        }

    @staticmethod
    def get_memory_metrics() -> dict[str, Any]:
        """Get memory usage metrics."""
        mem = psutil.virtual_memory()
        return {
            "total_gb": round(mem.total / (1024**3), 2),
            "used_gb": round(mem.used / (1024**3), 2),
            "available_gb": round(mem.available / (1024**3), 2),
            "usage_percent": mem.percent,
        }

    @staticmethod
    def get_storage_metrics() -> dict[str, Any]:
        """Get disk storage metrics."""
        disk = psutil.disk_usage("/")
        return {
            "total_gb": round(disk.total / (1024**3), 2),
            "used_gb": round(disk.used / (1024**3), 2),
            "free_gb": round(disk.free / (1024**3), 2),
            "usage_percent": round(disk.percent, 1),
        }

    @staticmethod
    def get_database_metrics() -> dict[str, Any]:
        """Get database metrics."""
        import os

        try:
            db_engine = settings.DATABASES["default"]["ENGINE"]

            if "sqlite" in db_engine:
                # SQLite: get file size
                db_path = settings.DATABASES["default"]["NAME"]
                if os.path.exists(db_path):
                    size_mb = os.path.getsize(db_path) / (1024 * 1024)
                else:
                    size_mb = 0
                return {
                    "size_mb": round(size_mb, 2),
                    "connections": 1,  # SQLite has single connection
                    "status": "healthy",
                    "engine": "sqlite",
                }
            else:
                # PostgreSQL
                with connection.cursor() as cursor:
                    # Get database size
                    cursor.execute(
                        "SELECT pg_database_size(current_database()) / 1024 / 1024 as size_mb"
                    )
                    row = cursor.fetchone()
                    size_mb = row[0] if row else 0

                    # Get connection count
                    cursor.execute(
                        "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database()"
                    )
                    row = cursor.fetchone()
                    connections = row[0] if row else 0

                return {
                    "size_mb": round(size_mb, 2),
                    "connections": connections,
                    "status": "healthy",
                    "engine": "postgresql",
                }
        except Exception as e:
            logger.warning(f"Failed to get database metrics: {e}")
            return {
                "size_mb": 0,
                "connections": 0,
                "status": "error",
                "error": str(e),
            }

    @classmethod
    def get_all_metrics(cls) -> dict[str, Any]:
        """Get all system metrics."""
        return {
            "cpu": cls.get_cpu_metrics(),
            "memory": cls.get_memory_metrics(),
            "storage": cls.get_storage_metrics(),
            "database": cls.get_database_metrics(),
            "timestamp": timezone.now().isoformat(),
        }


class ServiceHealthService:
    """Service for checking health of dependent services."""

    @staticmethod
    def check_database() -> dict[str, Any]:
        """Check database connectivity and latency."""
        start = time.time()
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            latency_ms = round((time.time() - start) * 1000, 2)
            return {
                "status": "healthy",
                "latency_ms": latency_ms,
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
            }

    @staticmethod
    def check_cache() -> dict[str, Any]:
        """Check cache connectivity."""
        start = time.time()
        try:
            from django.core.cache import cache

            cache.set("health_check", "ok", 1)
            value = cache.get("health_check")
            latency_ms = round((time.time() - start) * 1000, 2)

            if value == "ok":
                return {
                    "status": "healthy",
                    "latency_ms": latency_ms,
                }
            return {
                "status": "degraded",
                "error": "Cache read mismatch",
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
            }

    @staticmethod
    def check_task_queue() -> dict[str, Any]:
        """Check Django-Q2 task queue status."""
        try:
            from django_q.models import OrmQ
            from django_q.status import Stat

            # Get pending tasks count
            pending_tasks = OrmQ.objects.count()

            # Try to get cluster status
            try:
                stats = Stat.get_all()
                workers = len(stats)
            except Exception:
                workers = 0

            return {
                "status": "healthy" if workers > 0 else "degraded",
                "pending_tasks": pending_tasks,
                "active_workers": workers,
            }
        except ImportError:
            return {
                "status": "unavailable",
                "message": "Django-Q2 not installed",
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
            }

    @staticmethod
    def check_beesoft_social_api() -> dict[str, Any]:
        """
        Check the BeeSoft Social API, the one external service behind news, social search, AI analysis and scraping
        (GET /v1/status: one quick request, which makes no call further on).

        - unconfigured: BEESOFT_SOCIAL_API_URL or BEESOFT_SOCIAL_API_KEY is not set (or the URL is not one).
        - unhealthy: the service refused this deployment's client key (or address).
        - unavailable: the service could not be reached, or did not answer properly.
        - healthy: every capability that is enabled for this deployment (enabled_for_client, and not disabled) is
          working ("ok", or "unknown" before the service's first call).
        - degraded: anything else (an enabled capability failing).

        A capability that is not enabled does not count towards the status (a flow that needs it says so when it
        runs); the message, which summarises each capability and the service's version, names it "not enabled",
        "disabled" or "unconfigured".
        """
        from integrations import client as social_api
        from integrations.exceptions import IntegrationError, ServiceAuthError, ServiceConfigurationError

        checked = timezone.now().isoformat()
        start = time.monotonic()
        try:
            answer = social_api.get_client().status()
        except ServiceConfigurationError as e:
            return {"status": "unconfigured", "message": str(e), "last_check": checked}
        except ServiceAuthError as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "latency_ms": round((time.monotonic() - start) * 1000, 2),
                "last_check": checked,
            }
        except IntegrationError as e:
            return {
                "status": "unavailable",
                "error": str(e),
                "latency_ms": round((time.monotonic() - start) * 1000, 2),
                "last_check": checked,
            }
        latency_ms = round((time.monotonic() - start) * 1000, 2)

        capabilities = answer.get("capabilities")
        capabilities = capabilities if isinstance(capabilities, dict) else {}
        healthy = True
        summary = []
        for name in sorted(SOCIAL_API_CAPABILITIES):
            state = capabilities.get(name)
            state = state if isinstance(state, dict) else {}
            reported = state.get("status")
            reported = reported if isinstance(reported, str) and _STATE_RE.fullmatch(reported) else "unknown"
            enabled = bool(state.get("enabled_for_client")) and reported != "disabled"
            if enabled:
                healthy = healthy and reported in SOCIAL_API_WORKING_STATES
                summary.append(f"{name} {reported}")
            else:
                summary.append(f"{name} {reported if reported in ('disabled', 'unconfigured') else 'not enabled'}")
        version = answer.get("version")
        version = version if isinstance(version, str) and _VERSION_RE.fullmatch(version) else "unknown"
        summary.append(f"version {version}")
        return {
            "status": "healthy" if healthy else "degraded",
            "message": "; ".join(summary),
            "latency_ms": latency_ms,
            "last_check": checked,
        }

    @classmethod
    def get_all_service_status(cls) -> dict[str, Any]:
        """Get status of all services."""
        services = {
            "database": cls.check_database(),
            "cache": cls.check_cache(),
            "task_queue": cls.check_task_queue(),
            "beesoft_social_api": cls.check_beesoft_social_api(),
        }

        # Determine overall status
        statuses = [s.get("status") for s in services.values()]
        if all(s == "healthy" for s in statuses):
            overall = "healthy"
        elif any(s == "unhealthy" for s in statuses):
            overall = "unhealthy"
        else:
            overall = "degraded"

        return {
            "services": services,
            "overall_status": overall,
            "timestamp": timezone.now().isoformat(),
        }

    @classmethod
    def get_detailed_status(cls) -> dict[str, Any]:
        """Get detailed status including system info."""
        status = cls.get_all_service_status()

        # Add system info
        import platform

        status["system_info"] = {
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "hostname": platform.node(),
        }

        # Add Django info
        import django

        status["django_info"] = {
            "version": django.__version__,
            "debug": settings.DEBUG,
        }

        # Add uptime info
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot_time
        status["uptime"] = {
            "boot_time": boot_time.isoformat(),
            "uptime_days": uptime.days,
            "uptime_hours": uptime.seconds // 3600,
        }

        return status

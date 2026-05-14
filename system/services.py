"""
Services for system monitoring.

Provides system metrics collection and service health checks.
"""
import logging
import time
from datetime import datetime, timedelta
from typing import Any

import psutil
from django.conf import settings
from django.db import connection
from django.utils import timezone

logger = logging.getLogger(__name__)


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
    def check_external_api(name: str, check_func: callable) -> dict[str, Any]:
        """Generic external API health check."""
        start = time.time()
        try:
            result = check_func()
            latency_ms = round((time.time() - start) * 1000, 2)
            return {
                "status": "healthy" if result else "degraded",
                "latency_ms": latency_ms,
                "last_check": timezone.now().isoformat(),
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "last_check": timezone.now().isoformat(),
            }

    @classmethod
    def check_newsdata_api(cls) -> dict[str, Any]:
        """Check NewsData API availability."""
        api_key = getattr(settings, "NEWSDATA_API_KEY", None)
        if not api_key:
            return {
                "status": "unconfigured",
                "message": "API key not configured",
            }
        return {
            "status": "configured",
            "last_check": timezone.now().isoformat(),
        }

    @classmethod
    def check_apidirect_api(cls) -> dict[str, Any]:
        """Check API Direct social-listening API availability."""
        api_key = getattr(settings, "APIDIRECT_API_KEY", None)
        if not api_key:
            return {
                "status": "unconfigured",
                "message": "API key not configured",
            }
        return {
            "status": "configured",
            "last_check": timezone.now().isoformat(),
        }

    @classmethod
    def check_gemini_api(cls) -> dict[str, Any]:
        """Check Gemini API availability."""
        api_key = getattr(settings, "GEMINI_API_KEY", None)
        if not api_key:
            return {
                "status": "unconfigured",
                "message": "API key not configured",
            }
        return {
            "status": "configured",
            "last_check": timezone.now().isoformat(),
        }

    @classmethod
    def check_apify_api(cls) -> dict[str, Any]:
        """Check Apify API availability."""
        api_key = getattr(settings, "APIFY_API_KEY", None)
        if not api_key:
            return {
                "status": "unconfigured",
                "message": "API key not configured",
            }
        return {
            "status": "configured",
            "last_check": timezone.now().isoformat(),
        }

    @classmethod
    def get_all_service_status(cls) -> dict[str, Any]:
        """Get status of all services."""
        services = {
            "database": cls.check_database(),
            "cache": cls.check_cache(),
            "task_queue": cls.check_task_queue(),
            "newsdata_api": cls.check_newsdata_api(),
            "apidirect_api": cls.check_apidirect_api(),
            "gemini_api": cls.check_gemini_api(),
            "apify_api": cls.check_apify_api(),
        }

        # Determine overall status
        statuses = [s.get("status") for s in services.values()]
        if all(s in ("healthy", "configured") for s in statuses):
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

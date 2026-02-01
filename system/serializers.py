"""
Serializers for system monitoring responses.

Provides response serialization for metrics and status endpoints.
"""
from rest_framework import serializers


class CPUMetricsSerializer(serializers.Serializer):
    """Serializer for CPU metrics."""

    usage_percent = serializers.FloatField()
    cores = serializers.IntegerField()
    cores_physical = serializers.IntegerField()


class MemoryMetricsSerializer(serializers.Serializer):
    """Serializer for memory metrics."""

    total_gb = serializers.FloatField()
    used_gb = serializers.FloatField()
    available_gb = serializers.FloatField()
    usage_percent = serializers.FloatField()


class StorageMetricsSerializer(serializers.Serializer):
    """Serializer for storage metrics."""

    total_gb = serializers.FloatField()
    used_gb = serializers.FloatField()
    free_gb = serializers.FloatField()
    usage_percent = serializers.FloatField()


class DatabaseMetricsSerializer(serializers.Serializer):
    """Serializer for database metrics."""

    size_mb = serializers.FloatField()
    connections = serializers.IntegerField()
    status = serializers.CharField()
    engine = serializers.CharField(required=False, allow_null=True)
    error = serializers.CharField(required=False, allow_null=True)


class SystemMetricsSerializer(serializers.Serializer):
    """Serializer for all system metrics."""

    cpu = CPUMetricsSerializer()
    memory = MemoryMetricsSerializer()
    storage = StorageMetricsSerializer()
    database = DatabaseMetricsSerializer()
    timestamp = serializers.DateTimeField()


class ServiceStatusSerializer(serializers.Serializer):
    """Serializer for individual service status."""

    status = serializers.CharField()
    latency_ms = serializers.FloatField(required=False, allow_null=True)
    error = serializers.CharField(required=False, allow_null=True)
    message = serializers.CharField(required=False, allow_null=True)
    last_check = serializers.DateTimeField(required=False, allow_null=True)
    pending_tasks = serializers.IntegerField(required=False, allow_null=True)
    active_workers = serializers.IntegerField(required=False, allow_null=True)


class AllServicesStatusSerializer(serializers.Serializer):
    """Serializer for all services status."""

    services = serializers.DictField(child=ServiceStatusSerializer())
    overall_status = serializers.CharField()
    timestamp = serializers.DateTimeField()


class SystemInfoSerializer(serializers.Serializer):
    """Serializer for system info."""

    python_version = serializers.CharField()
    platform = serializers.CharField()
    hostname = serializers.CharField()


class DjangoInfoSerializer(serializers.Serializer):
    """Serializer for Django info."""

    version = serializers.CharField()
    debug = serializers.BooleanField()


class UptimeSerializer(serializers.Serializer):
    """Serializer for uptime info."""

    boot_time = serializers.DateTimeField()
    uptime_days = serializers.IntegerField()
    uptime_hours = serializers.IntegerField()


class DetailedStatusSerializer(AllServicesStatusSerializer):
    """Serializer for detailed status including system info."""

    system_info = SystemInfoSerializer()
    django_info = DjangoInfoSerializer()
    uptime = UptimeSerializer()

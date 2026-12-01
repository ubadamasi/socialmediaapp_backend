from rest_framework import serializers

from .models import AuditEvent


class AuditEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditEvent
        fields = [
            "id",
            "occurred_at",
            "actor",
            "actor_email",
            "action",
            "outcome",
            "method",
            "path",
            "status_code",
            "target_type",
            "target_id",
            "ip_address",
            "user_agent",
            "details",
        ]
        read_only_fields = fields

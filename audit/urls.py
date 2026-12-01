from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .views import AuditEventViewSet

router = SimpleRouter()
router.register(r"events", AuditEventViewSet, basename="audit-events")

urlpatterns = [path("", include(router.urls))]

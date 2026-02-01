"""URL configuration for flows app."""

from rest_framework.routers import SimpleRouter

from flows.views import FlowExecutionViewSet

router = SimpleRouter()
router.register("", FlowExecutionViewSet, basename="flows")

urlpatterns = router.urls

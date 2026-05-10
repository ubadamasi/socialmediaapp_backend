"""URL configuration for flows app."""

from rest_framework.routers import SimpleRouter

from flows.views import FlowExecutionViewSet, FlowScheduleViewSet

router = SimpleRouter()
# Schedules registered first so /schedules/ does not collide with the
# blank-prefixed FlowExecutionViewSet routes.
router.register("schedules", FlowScheduleViewSet, basename="flow-schedules")
router.register("", FlowExecutionViewSet, basename="flows")

urlpatterns = router.urls

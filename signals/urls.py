"""URL configuration for signals app."""

from rest_framework.routers import SimpleRouter

from signals.views import SignalViewSet

router = SimpleRouter()
router.register("", SignalViewSet, basename="signals")

urlpatterns = router.urls

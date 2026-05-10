"""URL configuration for alerts app."""

from rest_framework.routers import SimpleRouter

from alerts.views import AlertViewSet, KeywordWatchlistViewSet

router = SimpleRouter()
# Watchlists registered first so /watchlists/ does not collide with the
# blank-prefixed AlertViewSet routes.
router.register("watchlists", KeywordWatchlistViewSet, basename="alert-watchlists")
router.register("", AlertViewSet, basename="alerts")

urlpatterns = router.urls

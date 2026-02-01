"""URL configuration for listening app."""

from rest_framework.routers import SimpleRouter

from listening.views import (
    NewsArticleViewSet,
    SocialPostViewSet,
    ListeningSessionViewSet,
)

router = SimpleRouter()
router.register("news", NewsArticleViewSet, basename="news")
router.register("posts", SocialPostViewSet, basename="posts")
router.register("sessions", ListeningSessionViewSet, basename="sessions")

urlpatterns = router.urls

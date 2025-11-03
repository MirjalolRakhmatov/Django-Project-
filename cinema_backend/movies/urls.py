from __future__ import annotations

from rest_framework.routers import DefaultRouter

from .views import MovieViewSet

app_name = "movies"

router = DefaultRouter()
router.register("", MovieViewSet, basename="movie")

urlpatterns = router.urls

from __future__ import annotations

from rest_framework.routers import DefaultRouter

from .views import CinemaHallViewSet

app_name = "cinemas"

router = DefaultRouter()
router.register("halls", CinemaHallViewSet, basename="hall")

urlpatterns = router.urls

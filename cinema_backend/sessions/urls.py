from __future__ import annotations

from rest_framework.routers import DefaultRouter

from .views import SessionViewSet

app_name = "sessions"

router = DefaultRouter()
router.register("", SessionViewSet, basename="session")

urlpatterns = router.urls

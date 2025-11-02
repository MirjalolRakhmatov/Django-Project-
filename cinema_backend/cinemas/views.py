from __future__ import annotations

from rest_framework import viewsets

from .models import CinemaHall
from .serializers import CinemaHallSerializer


class CinemaHallViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CinemaHall.objects.prefetch_related("seats").all()
    serializer_class = CinemaHallSerializer

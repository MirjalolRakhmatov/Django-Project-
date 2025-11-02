from __future__ import annotations

from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import filters, viewsets

from .models import Session
from .serializers import SessionSerializer


class SessionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SessionSerializer
    filter_backends = [filters.OrderingFilter, filters.SearchFilter]
    search_fields = ("movie__title", "hall__name")
    ordering_fields = ("start_time", "base_price")
    ordering = ("start_time",)

    def get_queryset(self):  # type: ignore[override]
        queryset = (
            Session.objects.select_related("movie", "hall")
            .prefetch_related("hall__seats")
            .filter(is_active=True, end_time__gt=timezone.now())
        )
        movie_id = self.request.query_params.get("movie")
        if movie_id:
            queryset = queryset.filter(movie_id=movie_id)
        hall_id = self.request.query_params.get("hall")
        if hall_id:
            queryset = queryset.filter(hall_id=hall_id)
        start_from = self.request.query_params.get("from")
        if start_from:
            parsed = parse_datetime(start_from)
            if parsed:
                queryset = queryset.filter(start_time__gte=parsed)
        start_to = self.request.query_params.get("to")
        if start_to:
            parsed = parse_datetime(start_to)
            if parsed:
                queryset = queryset.filter(start_time__lte=parsed)
        return queryset

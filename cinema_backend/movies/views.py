from __future__ import annotations

from rest_framework import filters, viewsets

from .models import Movie
from .serializers import MovieSerializer


class MovieViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Movie.objects.prefetch_related("genres").all()
    serializer_class = MovieSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ("title", "description", "genres__name")
    ordering_fields = ("title", "release_date", "created_at")
    ordering = ("title",)

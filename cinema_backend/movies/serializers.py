from __future__ import annotations

from rest_framework import serializers

from .models import Genre, Movie


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ("id", "name", "slug")


class MovieSerializer(serializers.ModelSerializer):
    genres = GenreSerializer(many=True, read_only=True)

    class Meta:
        model = Movie
        fields = (
            "id",
            "title",
            "slug",
            "description",
            "duration",
            "poster",
            "release_date",
            "genres",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("slug", "created_at", "updated_at")

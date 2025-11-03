from __future__ import annotations

from django.contrib import admin

from .models import Genre, Movie


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "duration", "release_date")
    search_fields = ("title",)
    list_filter = ("genres", "release_date")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("genres",)

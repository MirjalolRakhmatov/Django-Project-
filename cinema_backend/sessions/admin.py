from __future__ import annotations

from django.contrib import admin

from .models import Session


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ("movie", "hall", "start_time", "end_time", "is_active")
    list_filter = ("hall", "movie", "is_active")
    search_fields = ("movie__title", "hall__name")
    ordering = ("-start_time",)

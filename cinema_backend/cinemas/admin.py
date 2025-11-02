from __future__ import annotations

from django.contrib import admin

from .models import CinemaHall, Seat


class SeatInline(admin.TabularInline):
    model = Seat
    extra = 0
    fields = ("row_number", "seat_number", "seat_type", "is_active")
    ordering = ("row_number", "seat_number")


@admin.register(CinemaHall)
class CinemaHallAdmin(admin.ModelAdmin):
    list_display = ("name", "total_rows", "seats_per_row")
    search_fields = ("name",)
    inlines = [SeatInline]


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ("hall", "row_number", "seat_number", "seat_type", "is_active")
    list_filter = ("hall", "seat_type", "is_active")
    search_fields = ("hall__name",)
    ordering = ("hall", "row_number", "seat_number")

from __future__ import annotations

from django.contrib import admin

from .models import Booking, BookingSeat


class BookingSeatInline(admin.TabularInline):
    model = BookingSeat
    extra = 0
    readonly_fields = ("seat", "price")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "session", "status", "total_price", "created_at")
    list_filter = ("status", "session__hall", "session__movie")
    search_fields = ("user__email", "session__movie__title")
    inlines = [BookingSeatInline]
    readonly_fields = ("created_at", "updated_at", "paid_at")


@admin.register(BookingSeat)
class BookingSeatAdmin(admin.ModelAdmin):
    list_display = ("booking", "seat", "price")
    list_filter = ("seat__hall",)
    search_fields = ("booking__user__email",)

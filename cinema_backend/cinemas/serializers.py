from __future__ import annotations

from rest_framework import serializers

from .models import CinemaHall, Seat


class SeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seat
        fields = ("id", "row_number", "seat_number", "seat_type", "is_active")
        read_only_fields = ("id",)


class CinemaHallSerializer(serializers.ModelSerializer):
    seats = SeatSerializer(many=True, read_only=True)

    class Meta:
        model = CinemaHall
        fields = ("id", "name", "description", "total_rows", "seats_per_row", "seats")
        read_only_fields = ("id",)

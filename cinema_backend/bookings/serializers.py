from __future__ import annotations

from typing import Any

from django.db import transaction
from rest_framework import serializers

from cinemas.serializers import SeatSerializer
from sessions.models import Session
from sessions.serializers import SessionSerializer

from .models import Booking, BookingSeat


class BookingSeatSerializer(serializers.ModelSerializer):
    seat = SeatSerializer(read_only=True)

    class Meta:
        model = BookingSeat
        fields = ("seat", "price")


class BookingSerializer(serializers.ModelSerializer):
    session = SessionSerializer(read_only=True)
    seats = BookingSeatSerializer(source="bookingseat_set", many=True, read_only=True)

    class Meta:
        model = Booking
        fields = (
            "id",
            "session",
            "status",
            "total_price",
            "paid_at",
            "expires_at",
            "created_at",
            "updated_at",
            "seats",
        )
        read_only_fields = fields


class BookingCreateSerializer(serializers.ModelSerializer):
    session_id = serializers.PrimaryKeyRelatedField(source="session", queryset=Session.objects.all(), write_only=True)
    seat_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        write_only=True,
        allow_empty=False,
        help_text="List of seat IDs to reserve",
    )

    class Meta:
        model = Booking
        fields = ("session_id", "seat_ids")

    def validate(self, attrs: dict[str, Any]):  # type: ignore[override]
        session: Session = attrs["session"]
        if not session.is_bookable:
            raise serializers.ValidationError("This session is no longer available for booking.")
        return attrs

    @transaction.atomic
    def create(self, validated_data: dict[str, Any]) -> Booking:  # type: ignore[override]
        seat_ids = validated_data.pop("seat_ids")
        request = self.context["request"]
        booking = Booking.objects.create(user=request.user, **validated_data)
        booking.set_seats(seat_ids)
        return booking


class BookingHistorySerializer(BookingSerializer):
    class Meta(BookingSerializer.Meta):
        fields = BookingSerializer.Meta.fields

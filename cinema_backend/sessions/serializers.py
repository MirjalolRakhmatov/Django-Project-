from __future__ import annotations

from rest_framework import serializers

from cinemas.serializers import SeatSerializer
from movies.serializers import MovieSerializer

from .models import Session


class SessionSerializer(serializers.ModelSerializer):
    movie = MovieSerializer(read_only=True)
    available_seats = serializers.SerializerMethodField()
    hall = serializers.CharField(source="hall.name", read_only=True)
    hall_id = serializers.IntegerField(source="hall.id", read_only=True)

    class Meta:
        model = Session
        fields = (
            "id",
            "movie",
            "hall_id",
            "hall",
            "start_time",
            "end_time",
            "base_price",
            "is_active",
            "is_bookable",
            "available_seats",
        )
        read_only_fields = fields

    def get_available_seats(self, obj: Session):
        seats = obj.available_seats().order_by("row_number", "seat_number")
        return SeatSerializer(seats, many=True).data

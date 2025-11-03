from __future__ import annotations

from django.db import models


class CinemaHall(models.Model):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    total_rows = models.PositiveIntegerField(default=10)
    seats_per_row = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Seat(models.Model):
    class SeatType(models.TextChoices):
        STANDARD = "standard", "Standard"
        VIP = "vip", "VIP"
        ACCESSIBLE = "accessible", "Accessible"
    
    hall = models.ForeignKey(CinemaHall, related_name="seats", on_delete=models.CASCADE)
    row_number = models.PositiveIntegerField()
    seat_number = models.PositiveIntegerField()
    seat_type = models.CharField(max_length=20, choices=SeatType.choices, default=SeatType.STANDARD)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("hall", "row_number", "seat_number")
        ordering = ["hall", "row_number", "seat_number"]

    def __str__(self) -> str:
        return f"{self.hall.name} R{self.row_number}S{self.seat_number}"

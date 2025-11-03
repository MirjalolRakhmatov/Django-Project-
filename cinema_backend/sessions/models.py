from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from cinemas.models import CinemaHall
from movies.models import Movie


class Session(models.Model):
    movie = models.ForeignKey(Movie, related_name="sessions", on_delete=models.CASCADE)
    hall = models.ForeignKey(CinemaHall, related_name="sessions", on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    base_price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["start_time"]
        indexes = [
            models.Index(fields=["hall", "start_time"]),
        ]
        constraints = [
            models.UniqueConstraint(fields=["hall", "start_time"], name="unique_session_start_per_hall"),
        ]

    def __str__(self) -> str:
        return f"{self.movie.title} in {self.hall.name} at {self.start_time:%Y-%m-%d %H:%M}"

    def clean(self) -> None:
        if self.end_time <= self.start_time:
            raise ValidationError("Session end time must be after start time.")
        overlapping = (
            Session.objects.filter(hall=self.hall)
            .exclude(pk=self.pk)
            .filter(start_time__lt=self.end_time, end_time__gt=self.start_time)
        )
        if overlapping.exists():
            raise ValidationError("Session times overlap with another session in the same hall.")

    def save(self, *args, **kwargs):  # type: ignore[override]
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def has_started(self) -> bool:
        return timezone.now() >= self.start_time

    @property
    def is_bookable(self) -> bool:
        return self.is_active and not self.has_started

    def available_seats(self):
        booked_seat_ids = (
            self.bookings.filter(status__in=["confirmed", "paid"]).values_list("seats__id", flat=True).distinct()
        )
        return self.hall.seats.filter(is_active=True).exclude(id__in=booked_seat_ids)

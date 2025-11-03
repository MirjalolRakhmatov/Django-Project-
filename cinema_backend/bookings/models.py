from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.utils import timezone

from cinemas.models import Seat
from sessions.models import Session

User = settings.AUTH_USER_MODEL


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        PAID = "paid", "Paid"
        CANCELLED = "cancelled", "Cancelled"

    user = models.ForeignKey(User, related_name="bookings", on_delete=models.CASCADE)
    session = models.ForeignKey(Session, related_name="bookings", on_delete=models.CASCADE)
    seats = models.ManyToManyField(Seat, through="BookingSeat", related_name="bookings")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    paid_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["session", "user", "status"],
                name="unique_active_booking_per_session",
                condition=models.Q(status__in=[Status.PENDING, Status.CONFIRMED]),
            )
        ]

    def __str__(self) -> str:
        return f"Booking #{self.pk} by {self.user} for {self.session}"

    def clean(self) -> None:
        if not self.session.is_bookable and self.status in {self.Status.PENDING, self.Status.CONFIRMED}:
            raise ValidationError("Cannot keep a pending booking for a session that has started or is inactive.")

    def save(self, *args, **kwargs):  # type: ignore[override]
        self.full_clean()
        if not self.expires_at:
            timeout_minutes = getattr(settings, "BOOKING_PAYMENT_TIMEOUT_MINUTES", 15)
            self.expires_at = timezone.now() + timedelta(minutes=timeout_minutes)
        super().save(*args, **kwargs)

    @transaction.atomic
    def set_seats(self, seat_ids: list[int]) -> None:
        hall = self.session.hall
        seats = hall.seats.filter(id__in=seat_ids, is_active=True).select_for_update()
        if seats.count() != len(set(seat_ids)):
            raise ValidationError("One or more seats are invalid or inactive.")

        conflicting = (
            BookingSeat.objects.select_for_update()
            .filter(
                seat_id__in=seat_ids,
                booking__session=self.session,
                booking__status__in=[self.Status.PENDING, self.Status.CONFIRMED, self.Status.PAID],
            )
            .exclude(booking=self)
        )
        if conflicting.exists():
            raise ValidationError("Selected seat is already booked for this session.")

        self.bookingseat_set.all().delete()
        total = Decimal("0.00")
        for seat in seats:
            price = self._calculate_seat_price(seat)
            BookingSeat.objects.create(booking=self, seat=seat, price=price)
            total += price
        self.total_price = total
        self.status = self.Status.CONFIRMED
        self.save(update_fields=["total_price", "status", "updated_at"])

    def _calculate_seat_price(self, seat: Seat) -> Decimal:
        multiplier = {
            Seat.SeatType.STANDARD: Decimal("1.0"),
            Seat.SeatType.VIP: Decimal("1.5"),
            Seat.SeatType.ACCESSIBLE: Decimal("1.0"),
        }[seat.seat_type]
        base = Decimal(self.session.base_price)
        return (base * multiplier).quantize(Decimal("0.01"))

    def mark_as_paid(self) -> None:
        if self.status == self.Status.CANCELLED:
            raise ValidationError("Cannot pay for a cancelled booking.")
        self.status = self.Status.PAID
        self.paid_at = timezone.now()
        self.save(update_fields=["status", "paid_at", "updated_at"])

    def cancel(self) -> None:
        if self.status == self.Status.PAID:
            raise ValidationError("Cannot cancel a paid booking.")
        self.status = self.Status.CANCELLED
        self.save(update_fields=["status", "updated_at"])


class BookingSeat(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        unique_together = ("booking", "seat")
        ordering = ["booking", "seat__row_number", "seat__seat_number"]

    def __str__(self) -> str:
        return f"{self.seat} for booking {self.booking_id}"

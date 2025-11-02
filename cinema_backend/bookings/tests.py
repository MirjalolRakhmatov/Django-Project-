from __future__ import annotations

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from bookings.models import Booking
from cinemas.models import CinemaHall, Seat
from movies.models import Movie
from sessions.models import Session

User = get_user_model()


class BookingModelTests(TestCase):
    def setUp(self):  # type: ignore[override]
        self.user = User.objects.create_user(email="user@example.com", password="StrongPass123")
        self.hall = CinemaHall.objects.create(name="Hall 1", total_rows=2, seats_per_row=2)
        self.seat1 = Seat.objects.create(hall=self.hall, row_number=1, seat_number=1, seat_type=Seat.SeatType.STANDARD)
        self.seat2 = Seat.objects.create(hall=self.hall, row_number=1, seat_number=2, seat_type=Seat.SeatType.VIP)
        self.movie = Movie.objects.create(title="Movie", description="Desc", duration=120)
        now = timezone.now() + timedelta(hours=1)
        self.session = Session.objects.create(
            movie=self.movie,
            hall=self.hall,
            start_time=now,
            end_time=now + timedelta(hours=2),
            base_price="10.00",
        )

    def test_booking_reserves_seats(self):
        booking = Booking.objects.create(user=self.user, session=self.session)
        booking.set_seats([self.seat1.id, self.seat2.id])
        self.assertEqual(booking.seats.count(), 2)
        self.assertEqual(booking.status, Booking.Status.CONFIRMED)

    def test_cannot_double_book_same_seat(self):
        booking1 = Booking.objects.create(user=self.user, session=self.session)
        booking1.set_seats([self.seat1.id])
        booking2 = Booking.objects.create(user=self.user, session=self.session)
        with self.assertRaises(ValidationError):
            booking2.set_seats([self.seat1.id])

    def test_cannot_book_started_session(self):
        self.session.start_time = timezone.now() - timedelta(hours=1)
        self.session.end_time = timezone.now() + timedelta(hours=1)
        self.session.save()
        booking = Booking(user=self.user, session=self.session)
        with self.assertRaises(ValidationError):
            booking.full_clean()

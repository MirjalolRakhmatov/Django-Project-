from __future__ import annotations

from rest_framework import decorators, mixins, permissions, response, status, viewsets

from .models import Booking
from .permissions import IsBookingOwnerOrStaff
from .serializers import BookingCreateSerializer, BookingSerializer


class BookingViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = BookingSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):  # type: ignore[override]
        queryset = Booking.objects.select_related("session__movie", "session__hall", "user").prefetch_related(
            "bookingseat_set__seat"
        )
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(user=self.request.user)

    def get_serializer_class(self):  # type: ignore[override]
        if self.action == "create":
            return BookingCreateSerializer
        return super().get_serializer_class()

    def get_permissions(self):  # type: ignore[override]
        if self.action in {"retrieve", "cancel", "pay"}:
            return [permissions.IsAuthenticated(), IsBookingOwnerOrStaff()]
        return [permission() for permission in self.permission_classes]

    def perform_create(self, serializer):  # type: ignore[override]
        serializer.save()

    def create(self, request, *args, **kwargs):  # type: ignore[override]
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        output_serializer = BookingSerializer(instance=booking, context=self.get_serializer_context())
        headers = self.get_success_headers(output_serializer.data)
        return response.Response(output_serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    @decorators.action(detail=True, methods=["post"], url_path="pay")
    def pay(self, request, *args, **kwargs):
        booking = self.get_object()
        booking.mark_as_paid()
        serializer = self.get_serializer(booking)
        return response.Response(serializer.data, status=status.HTTP_200_OK)

    @decorators.action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, *args, **kwargs):
        booking = self.get_object()
        booking.cancel()
        serializer = self.get_serializer(booking)
        return response.Response(serializer.data, status=status.HTTP_200_OK)

from __future__ import annotations

from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, response, status
from rest_framework_simplejwt.views import TokenObtainPairView

from bookings.serializers import BookingHistorySerializer

from .serializers import ChangePasswordSerializer, RegisterSerializer, UserSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = (permissions.AllowAny,)


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):  # type: ignore[override]
        return self.request.user


class ChangePasswordView(generics.UpdateAPIView):
    serializer_class = ChangePasswordSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):  # type: ignore[override]
        return self.request.user

    def update(self, request, *args, **kwargs):  # type: ignore[override]
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return response.Response({"detail": "Password updated successfully."}, status=status.HTTP_200_OK)


class BookingHistoryView(generics.ListAPIView):
    serializer_class = BookingHistorySerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):  # type: ignore[override]
        return (
            self.request.user.bookings.select_related("session__movie", "session__hall")
            .prefetch_related("bookingseat_set__seat")
            .order_by("-created_at")
        )


class CustomTokenObtainPairView(TokenObtainPairView):
    """Proxy view to allow custom serializer extension in the future."""

    permission_classes = (permissions.AllowAny,)

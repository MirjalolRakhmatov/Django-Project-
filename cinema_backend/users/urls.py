from __future__ import annotations

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    BookingHistoryView,
    ChangePasswordView,
    CustomTokenObtainPairView,
    ProfileView,
    RegisterView,
)

app_name = "users"

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("token/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("me/", ProfileView.as_view(), name="profile"),
    path("me/password/", ChangePasswordView.as_view(), name="change_password"),
    path("me/bookings/", BookingHistoryView.as_view(), name="booking_history"),
]

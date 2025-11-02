from __future__ import annotations

from rest_framework import permissions


class IsBookingOwnerOrStaff(permissions.BasePermission):
    """Allow access to booking owners or staff users."""

    def has_object_permission(self, request, view, obj) -> bool:  # type: ignore[override]
        return request.user.is_staff or obj.user == request.user

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.test import TestCase

from .serializers import RegisterSerializer

User = get_user_model()


class RegisterSerializerTests(TestCase):
    def test_register_serializer_creates_user(self):
        data = {
            "email": "test@example.com",
            "password": "StrongPass123",
            "password_confirm": "StrongPass123",
            "first_name": "Test",
            "last_name": "User",
        }
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        user = serializer.save()
        self.assertEqual(user.email, data["email"])
        self.assertTrue(user.check_password(data["password"]))

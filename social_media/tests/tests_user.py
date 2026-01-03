from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient


User = get_user_model()


def detail_url(endpoint, pk):
    return reverse(f"social-media:{endpoint}-detail", args=[pk])


class UserCreationTests(TestCase):

    def setUp(self):
        self.client = APIClient()

    def test_create_user_with_email_successful(self):
        payload = {
            "email": "test@example.com",
            "password": "testpass123",
        }

        response = self.client.post(
            reverse("social-media:create-user"), payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email=payload["email"])
        self.assertTrue(user.check_password(payload["password"]))
        self.assertNotIn("password", response.data)

    def test_user_with_email_exists_error(self):
        payload = {
            "email": "test@example.com",
            "password": "testpass123",
        }
        User.objects.create_user(**payload)

        response = self.client.post(
            reverse("social-media:create-user"), payload)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_password_too_short_error(self):
        payload = {
            "email": "test@example.com",
            "password": "pw",
        }

        response = self.client.post(
            reverse("social-media:create-user"), payload)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        user_exists = User.objects.filter(email=payload["email"]).exists()
        self.assertFalse(user_exists)

    def test_profile_created_automatically_on_user_creation(self):
        user = User.objects.create_user(
            email="test@example.com",
            password="testpass123"
        )

        self.assertTrue(hasattr(user, "profile"))
        self.assertEqual(user.profile.user, user)

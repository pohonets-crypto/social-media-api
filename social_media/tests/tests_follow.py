from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from social_media.models import Follow

FOLLOW_URL = reverse("social-media:follow-list")

User = get_user_model()


class FollowModelTests(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(
            email="user1@test.com",
            password="testpass123"
        )
        self.user2 = User.objects.create_user(
            email="user2@test.com",
            password="testpass123"
        )

    def test_user_cannot_follow_self_model_validation(self):
        follow = Follow(
            follower=self.user1.profile,
            followed=self.user1.profile
        )

        with self.assertRaises(Exception) as context:
            follow.save()

        self.assertIn("can't follow yourself", str(context.exception).lower())

    def test_unique_follow_constraint(self):
        Follow.objects.create(
            follower=self.user1.profile,
            followed=self.user2.profile
        )

        follow = Follow(
            follower=self.user1.profile,
            followed=self.user2.profile
        )

        with self.assertRaises(Exception):
            follow.save()

    def test_follow_creation_success(self):
        follow = Follow.objects.create(
            follower=self.user1.profile,
            followed=self.user2.profile
        )

        self.assertEqual(follow.follower, self.user1.profile)
        self.assertEqual(follow.followed, self.user2.profile)


class FollowAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(
            email="user1@test.com",
            password="testpass123"
        )
        self.user2 = User.objects.create_user(
            email="user2@test.com",
            password="testpass123"
        )

    def test_user_cannot_follow_self_api(self):
        self.client.force_authenticate(user=self.user1)

        payload = {
            "followed": self.user1.profile.id,
        }

        response = self.client.post(FOLLOW_URL, payload)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn(
            "You can't follow yourself",
            str(response.data)
        )

    def test_anonymous_user_cannot_create_follow(self):
        payload = {
            "followed": self.user2.profile.id,
        }

        response = self.client.post(FOLLOW_URL, payload)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_follow_creation_sets_follower_automatically(self):
        self.client.force_authenticate(user=self.user1)

        payload = {
            "followed": self.user2.profile.id,
        }

        response = self.client.post(FOLLOW_URL, payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        follow = Follow.objects.get(id=response.data["id"])
        self.assertEqual(follow.follower, self.user1.profile)
        self.assertEqual(follow.followed, self.user2.profile)

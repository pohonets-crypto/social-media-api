from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from social_media.models import Post, Like


LIKE_URL = reverse("social-media:like-list")

User = get_user_model()


class LikeAPITests(TestCase):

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
        self.post = Post.objects.create(
            author=self.user2.profile,
            content="Test post content",
            is_published=True
        )

    def test_user_cannot_like_post_twice(self):
        self.client.force_authenticate(user=self.user1)

        payload = {
            "post": self.post.id,
        }

        response = self.client.post(LIKE_URL, payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        response = self.client.post(LIKE_URL, payload)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("already liked", str(response.data).lower())

    def test_like_creation_sets_author_automatically(self):
        self.client.force_authenticate(user=self.user1)

        payload = {
            "post": self.post.id,
        }

        response = self.client.post(LIKE_URL, payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        like = Like.objects.get(id=response.data["id"])
        self.assertEqual(like.author, self.user1.profile)
        self.assertEqual(like.post, self.post)

    def test_anonymous_user_cannot_like(self):
        payload = {
            "post": self.post.id,
        }

        response = self.client.post(LIKE_URL, payload)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

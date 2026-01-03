from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from social_media.models import Post, User, Media, Tag


POST_URL = reverse("social-media:post-list")


class PostCreationTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="user@test.com",
            password="testpass123"
        )
        self.media = Media.objects.create()
        self.tag1 = Tag.objects.create(name="tag1")
        self.tag2 = Tag.objects.create(name="tag2")

    def test_create_post_with_media_and_tags(self):
        self.client.force_authenticate(user=self.user)

        payload = {
            "content": "Test post with media and tags",
            "media_ids": [self.media.id],
            "tag_ids": [self.tag1.id, self.tag2.id],
            "is_published": True
        }

        response = self.client.post(POST_URL, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        post = Post.objects.get(id=response.data["id"])
        self.assertEqual(post.author, self.user.profile)
        self.assertEqual(post.media.count(), 1)
        self.assertEqual(post.tags.count(), 2)
        self.assertIn(self.tag1, post.tags.all())
        self.assertIn(self.tag2, post.tags.all())

    def test_post_author_set_automatically(self):
        self.client.force_authenticate(user=self.user)

        payload = {
            "content": "Test post content",
            "media_ids": [],
            "is_published": True
        }

        response = self.client.post(POST_URL, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        post = Post.objects.get(id=response.data["id"])
        self.assertEqual(post.author, self.user.profile)

    def test_anonymous_user_cannot_create_post(self):
        payload = {
            "content": "Test post content",
            "media_ids": [],
            "is_published": True
        }

        response = self.client.post(POST_URL, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

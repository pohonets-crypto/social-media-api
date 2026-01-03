from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from social_media.models import Post, User, Comment

COMMENT_URL = reverse("social-media:comment-list")


class CommentCreationTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="user@test.com",
            password="testpass123"
        )
        self.post = Post.objects.create(
            author=self.user.profile,
            content="Test post",
            is_published=True
        )

    def test_comment_author_set_automatically(self):
        self.client.force_authenticate(user=self.user)

        payload = {
            "content": "Test comment",
            "post": self.post.id
        }

        response = self.client.post(
            COMMENT_URL,
            payload
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        comment = Comment.objects.get(id=response.data["id"])
        self.assertEqual(comment.author, self.user.profile)
        self.assertEqual(comment.post, self.post)

    def test_anonymous_user_cannot_create_comment(self):
        payload = {
            "content": "Test comment",
            "post": self.post.id
        }

        response = self.client.post(
            COMMENT_URL,
            payload
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

from django.test import TestCase
from rest_framework.test import APIClient

from social_media.models import User, Profile, Follow, Post, Like, Comment


# Create your tests here.
class ModelTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="user@mail.com",
            password="user12345",
        )
        self.client.force_authenticate(user=self.user)

    def test_profile_str_method(self):
        profile = Profile.objects.get(user=self.user)

        self.assertEqual(str(profile), profile.user.email)

    def test_follow_str_method(self):
        follower = Profile.objects.get(user=self.user)
        user1 = User.objects.create_user(
            email="user1@mail.com",
            password="user11234",
        )
        followed = Profile.objects.get(user=user1)
        follow = Follow.objects.create(
            follower=follower,
            followed=followed,
        )
        self.assertEqual(str(follow), followed.user.email)

    def test_post_str_method(self):
        author = Profile.objects.get(user=self.user)
        post = Post.objects.create(
            author=author,
            content="test",
            is_published=True,
        )
        self.assertEqual(str(post), f"Post by {author.user.email}")

    def test_like_str_method(self):
        author = Profile.objects.get(user=self.user)
        post = Post.objects.create(
            author=author,
            content="test",
            is_published=True,
        )
        like = Like.objects.create(
            author=author,
            post=post,
        )
        self.assertEqual(str(like),
                         f"Like by {author.user.email}")

    def test_comment_str_method(self):
        author = Profile.objects.get(user=self.user)
        post = Post.objects.create(
            author=author,
            content="test",
            is_published=True,
        )
        comment = Comment.objects.create(
            author=author,
            post=post,
            content="test",
        )
        self.assertEqual(str(comment), f"Comment by {author.user.email}")

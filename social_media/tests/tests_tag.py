from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from social_media.models import User, Tag

TAG_URL = reverse("social-media:tag-list")


class TagTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="user@test.com",
            password="testpass123"
        )

    def test_tag_name_must_be_unique(self):
        Tag.objects.create(name="python")

        with self.assertRaises(Exception):
            Tag.objects.create(name="python")

    def test_anonymous_can_list_tags(self):
        Tag.objects.create(name="python")
        Tag.objects.create(name="django")

        response = self.client.get(TAG_URL)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_authenticated_user_can_create_tag(self):

        self.client.force_authenticate(user=self.user)

        payload = {"name": "newtag"}

        response = self.client.post(TAG_URL, payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Tag.objects.filter(name="newtag").exists())

from django.test import TestCase
from django.contrib.auth import get_user_model
from social_media.models import Profile


class ProfileSignalTests(TestCase):

    def test_profile_created_for_new_user(self):
        user = get_user_model().objects.create_user(
            email="signal@test.com",
            password="test12345"
        )

        self.assertTrue(
            Profile.objects.filter(user=user).exists()
        )

from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.profiles.models import UserProfile, ThemePreference

User = get_user_model()


class ProfileTests(APITestCase):
    """Integrates tests verifying profile auto-creation signals, fetches, updates, and constraints."""

    def setUp(self) -> None:
        self.profile_url = reverse("profiles:profile_me")
        
        self.user_credentials = {
            "username": "tester_profile",
            "email": "tester@sqlmentor.dev",
            "password": "SecurePassword123!"
        }
        
        # Creating user triggers signal to auto-generate profile
        self.user = User.objects.create_user(**self.user_credentials)
        
        # Generate JWT credentials for HTTP client
        from rest_framework_simplejwt.tokens import RefreshToken
        jwt_token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jwt_token.access_token}")

    def test_profile_auto_creation_signal(self) -> None:
        # Check if profile was created automatically by signals
        profile = UserProfile.objects.filter(user=self.user).first()
        self.assertIsNotNone(profile)
        self.assertEqual(profile.theme_preference, ThemePreference.DARK)

    def test_get_profile_success(self) -> None:
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(response.data["data"]["username"], "tester_profile")
        self.assertEqual(response.data["data"]["theme_preference"], "dark")

    def test_update_profile_success(self) -> None:
        update_data = {
            "display_name": "SQL Hero",
            "bio": "I love SQL joins.",
            "theme_preference": "light",
            "github_url": "https://github.com/sqlhero"
        }
        response = self.client.patch(self.profile_url, update_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        
        # Verify both User and UserProfile tables updated atomically
        self.assertEqual(response.data["data"]["display_name"], "SQL Hero")
        self.assertEqual(response.data["data"]["bio"], "I love SQL joins.")
        self.assertEqual(response.data["data"]["theme_preference"], "light")
        self.assertEqual(response.data["data"]["github_url"], "https://github.com/sqlhero")

        # Confirm database state
        self.user.refresh_from_db()
        self.assertEqual(self.user.display_name, "SQL Hero")
        self.assertEqual(self.user.profile.theme_preference, ThemePreference.LIGHT)

    def test_update_profile_validation_failed(self) -> None:
        # 1. Invalid theme preference value
        bad_data_1 = {"theme_preference": "invalid_theme"}
        response_1 = self.client.patch(self.profile_url, bad_data_1)
        self.assertEqual(response_1.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response_1.data["success"], False)

        # 2. Bio exceeding 300 characters limit
        bad_data_2 = {"bio": "a" * 301}
        response_2 = self.client.patch(self.profile_url, bad_data_2)
        self.assertEqual(response_2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response_2.data["success"], False)

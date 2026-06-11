import uuid
from datetime import timedelta
from django.urls import reverse
from django.utils import timezone
from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase
from apps.authentication.models import User, RefreshToken, LoginAttempt, PasswordReset
from apps.authentication.services import UserService


class AuthenticationTests(APITestCase):
    """Integrates tests verifying registration, logins, lockouts, token rotation, and password resets."""

    def setUp(self) -> None:
        self.register_url = reverse("authentication:register")
        self.login_url = reverse("authentication:login")
        self.refresh_url = reverse("authentication:token_refresh")
        self.logout_url = reverse("authentication:logout")
        self.change_password_url = reverse("authentication:password_change")
        self.reset_request_url = reverse("authentication:password_reset_request")
        self.reset_confirm_url = reverse("authentication:password_reset_confirm")

        self.user_data = {
            "username": "test_student",
            "email": "student@sqlmentor.dev",
            "password": "SecurePassword123!"
        }

    def test_user_registration_success(self) -> None:
        response = self.client.post(self.register_url, self.user_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(response.data["data"]["username"], "test_student")
        self.assertFalse("password" in response.data["data"])

    def test_user_registration_validation_failed(self) -> None:
        # Invalid username (no symbols allowed)
        bad_data = self.user_data.copy()
        bad_data["username"] = "bad-username-symbols"
        
        response = self.client.post(self.register_url, bad_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["success"], False)
        self.assertEqual(response.data["error"]["code"], "ERR_VALIDATION_FAILED")

    def test_user_login_success(self) -> None:
        # Create user
        user = UserService.register_user(**self.user_data)

        # Attempt Login
        login_data = {
            "username": self.user_data["username"],
            "password": self.user_data["password"]
        }
        response = self.client.post(self.login_url, login_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue("access_token" in response.data["data"])
        self.assertTrue("__Host-refresh-token" in response.cookies)

    def test_user_login_account_lockout(self) -> None:
        # Register user
        user = UserService.register_user(**self.user_data)

        # Trigger 5 failed attempts
        login_data = {
            "username": self.user_data["username"],
            "password": "wrong_password"
        }
        for _ in range(5):
            self.client.post(self.login_url, login_data)

        # 6th attempt should return 403 locked
        response = self.client.post(self.login_url, login_data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data["error"]["code"], "ERR_AUTH_LOCKED")

    def test_refresh_token_rotation_and_theft_prevention(self) -> None:
        user = UserService.register_user(**self.user_data)

        # Log in to get tokens
        _, access, refresh = UserService.authenticate_user(
            username=user.username,
            password=self.user_data["password"],
            ip_address="127.0.0.1"
        )

        # Set token in client cookie manually
        self.client.cookies["__Host-refresh-token"] = refresh

        # Rotate token
        response = self.client.post(self.refresh_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # New refresh token returned in cookie
        new_refresh = response.cookies["__Host-refresh-token"].value
        self.assertNotEqual(new_refresh, refresh)

        # Replay Attack Detection: Try using the old refresh token again
        self.client.cookies["__Host-refresh-token"] = refresh
        replay_response = self.client.post(self.refresh_url)
        self.assertEqual(replay_response.status_code, status.HTTP_401_UNAUTHORIZED)

        # The new refresh token should also be revoked automatically
        new_hash = UserService._hash_token(new_refresh)
        db_token = RefreshToken.objects.get(token_hash=new_hash)
        self.assertTrue(db_token.is_revoked)

    def test_change_password_success(self) -> None:
        user = UserService.register_user(**self.user_data)
        
        # Authenticate
        _, access, _ = UserService.authenticate_user(
            username=user.username,
            password=self.user_data["password"],
            ip_address="127.0.0.1"
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        change_data = {
            "old_password": self.user_data["password"],
            "new_password": "NewSecurePassword456!"
        }
        response = self.client.post(self.change_password_url, change_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Old credentials should fail to authenticate now
        with self.assertRaises(Exception):
            UserService.authenticate_user(
                username=user.username,
                password=self.user_data["password"],
                ip_address="127.0.0.1"
            )

    def test_password_reset_flow(self) -> None:
        user = UserService.register_user(**self.user_data)

        # Request reset
        request_data = {"email": self.user_data["email"]}
        response = self.client.post(self.reset_request_url, request_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Get token from DB since email delivery is not running in test env
        reset_db = PasswordReset.objects.filter(user=user, is_used=False).first()
        self.assertIsNotNone(reset_db)

        # Find raw token string by checking matching hash (simulate email link click)
        # For tests, we can retrieve via mock or mock check. Here we verify confirmation service logic directly
        raw_token = str(uuid.uuid4())
        reset_db.token_hash = UserService._hash_token(raw_token)
        reset_db.save()

        # Confirm reset
        confirm_data = {
            "token": raw_token,
            "new_password": "ResetPassword123!"
        }
        confirm_response = self.client.post(self.reset_confirm_url, confirm_data)
        self.assertEqual(confirm_response.status_code, status.HTTP_200_OK)

        # User password has been reset
        _, _, refresh = UserService.authenticate_user(
            username=user.username,
            password="ResetPassword123!",
            ip_address="127.0.0.1"
        )
        self.assertIsNotNone(refresh)

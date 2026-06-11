import hashlib
import uuid
from datetime import timedelta
from typing import Dict, Tuple, Optional
from django.utils import timezone
from django.db import transaction, models
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken as JWTRefreshToken
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied, ValidationError

from apps.authentication.models import User, RefreshToken, LoginAttempt, PasswordReset

class UserService:
    """Service layer coordinating authentication business logic."""

    LOCKOUT_LIMIT = 5
    LOCKOUT_DURATION_MINUTES = 15

    @staticmethod
    def _hash_token(token: str) -> str:
        """Helper to create SHA-256 hash of raw token for database lookup."""
        return hashlib.sha256(token.encode('utf-8')).hexdigest()

    @classmethod
    def check_lockout(cls, username: str, ip_address: str) -> bool:
        """Checks if a user/IP is currently locked out due to multiple login failures."""
        time_threshold = timezone.now() - timedelta(minutes=cls.LOCKOUT_DURATION_MINUTES)
        
        # Count failures in last 15 mins for this IP or username
        failures = LoginAttempt.objects.filter(
            was_successful=False,
            attempted_at__gte=time_threshold
        ).filter(
            models.Q(ip_address=ip_address) | models.Q(username_attempted=username)
        ).count()
        
        return failures >= cls.LOCKOUT_LIMIT

    @classmethod
    @transaction.atomic
    def register_user(cls, username: str, email: str, password: str) -> User:
        """Registers a new user inside database."""
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError({"username": "Username already exists."})
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError({"email": "Email already exists."})

        user = User.objects.create_user(username=username, email=email, password=password)
        return user

    @classmethod
    def authenticate_user(
        cls, username: str, password: str, ip_address: str, user_agent: Optional[str] = None
    ) -> Tuple[User, str, str]:
        """Validates credentials, logs login attempt, verifies lockouts, and generates tokens."""
        if cls.check_lockout(username, ip_address):
            LoginAttempt.objects.create(
                username_attempted=username,
                ip_address=ip_address,
                user_agent=user_agent,
                was_successful=False,
                failure_reason="account_locked"
            )
            raise PermissionDenied("Account locked. Please try again after 15 minutes.")

        user = authenticate(username=username, password=password)

        if not user or not user.is_active:
            reason = "inactive_user" if user and not user.is_active else "bad_credentials"
            LoginAttempt.objects.create(
                username_attempted=username,
                ip_address=ip_address,
                user_agent=user_agent,
                was_successful=False,
                failure_reason=reason
            )
            raise AuthenticationFailed("Invalid credentials.")

        # Successful Login
        LoginAttempt.objects.create(
            username_attempted=username,
            ip_address=ip_address,
            user_agent=user_agent,
            was_successful=True
        )

        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])

        # Create JWT SimpleJWT token
        jwt_token = JWTRefreshToken.for_user(user)
        raw_refresh = str(jwt_token)
        raw_access = str(jwt_token.access_token)

        # Store RefreshToken in DB for rotation and revocation
        token_hash = cls._hash_token(raw_refresh)
        expires_at = timezone.now() + jwt_token.lifetime

        RefreshToken.objects.create(
            user=user,
            token_hash=token_hash,
            family_id=uuid.uuid4(),
            expires_at=expires_at,
            user_agent=user_agent,
            ip_address=ip_address
        )

        return user, raw_access, raw_refresh

    @classmethod
    @transaction.atomic
    def refresh_user_token(
        cls, raw_refresh_token: str, ip_address: str, user_agent: Optional[str] = None
    ) -> Tuple[str, str]:
        """Rotates Refresh Token and issues new Access Token. 
        Implements Replay Attack Detection to revoke token families if reuse is detected.
        """
        token_hash = cls._hash_token(raw_refresh_token)
        
        try:
            db_token = RefreshToken.objects.select_for_update().get(token_hash=token_hash)
        except RefreshToken.DoesNotExist:
            raise AuthenticationFailed("Invalid refresh token.")

        if db_token.is_revoked:
            # Replay Attack Detected: Revoke all tokens in family
            RefreshToken.objects.filter(family_id=db_token.family_id).update(is_revoked=True)
            raise AuthenticationFailed("Security warning: Reuse of revoked token. Session terminated.")

        if db_token.is_expired():
            raise AuthenticationFailed("Refresh token expired.")

        user = db_token.user
        
        # Mark previous token revoked
        db_token.is_revoked = True
        db_token.save(update_fields=["is_revoked"])

        # Create new rotation tokens
        jwt_token = JWTRefreshToken.for_user(user)
        new_raw_refresh = str(jwt_token)
        new_raw_access = str(jwt_token.access_token)

        # Write new refresh token to DB sharing the family_id
        new_token_hash = cls._hash_token(new_raw_refresh)
        expires_at = timezone.now() + jwt_token.lifetime

        RefreshToken.objects.create(
            user=user,
            token_hash=new_token_hash,
            family_id=db_token.family_id,
            expires_at=expires_at,
            user_agent=user_agent,
            ip_address=ip_address
        )

        return new_raw_access, new_raw_refresh

    @classmethod
    @transaction.atomic
    def logout_user(cls, raw_refresh_token: str) -> None:
        """Revokes the refresh token, logging out the user session."""
        token_hash = cls._hash_token(raw_refresh_token)
        try:
            db_token = RefreshToken.objects.select_for_update().get(token_hash=token_hash)
            db_token.is_revoked = True
            db_token.save(update_fields=["is_revoked"])
        except RefreshToken.DoesNotExist:
            # Silently return if token does not exist to avoid revealing database states
            pass

    @classmethod
    @transaction.atomic
    def change_user_password(cls, user: User, old_password: str, new_password: str) -> None:
        """Changes password. Invalidates all sessions for security."""
        if not user.check_password(old_password):
            raise AuthenticationFailed("Invalid old password.")

        user.set_password(new_password)
        user.save(update_fields=["password"])

        # Revoke all tokens for this user
        RefreshToken.objects.filter(user=user).update(is_revoked=True)

    @classmethod
    @transaction.atomic
    def create_password_reset_request(cls, email: str, ip_address: Optional[str] = None) -> Optional[str]:
        """Generates reset token hash. Return raw token for notification delivery."""
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return None

        # Clean existing pending reset requests
        PasswordReset.objects.filter(user=user, is_used=False).update(is_used=True)

        raw_token = str(uuid.uuid4())
        token_hash = cls._hash_token(raw_token)
        expires_at = timezone.now() + timedelta(hours=1)

        PasswordReset.objects.create(
            user=user,
            token_hash=token_hash,
            expires_at=expires_at,
            ip_address=ip_address
        )

        return raw_token

    @classmethod
    @transaction.atomic
    def reset_password_with_token(cls, raw_token: str, new_password: str, ip_address: Optional[str] = None) -> None:
        """Resets user password utilizing the validation token."""
        token_hash = cls._hash_token(raw_token)
        
        try:
            reset_request = PasswordReset.objects.select_for_update().get(token_hash=token_hash, is_used=False)
        except PasswordReset.DoesNotExist:
            raise ValidationError({"token": "Invalid reset token."})

        if reset_request.is_expired():
            reset_request.is_used = True
            reset_request.save(update_fields=["is_used"])
            raise ValidationError({"token": "Expired reset token."})

        user = reset_request.user
        user.set_password(new_password)
        user.save(update_fields=["password"])

        reset_request.is_used = True
        reset_request.save(update_fields=["is_used"])

        # Revoke all sessions
        RefreshToken.objects.filter(user=user).update(is_revoked=True)

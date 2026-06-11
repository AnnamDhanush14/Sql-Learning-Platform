import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import RegexValidator, MinLengthValidator
from django.utils import timezone


class UserManager(BaseUserManager):
    """Custom manager for the User model to handle email normalization and creation."""

    def create_user(self, username: str, email: str, password: str = None, **extra_fields) -> 'User':
        if not email:
            raise ValueError("Email is required")
        if not username:
            raise ValueError("Username is required")
        
        email = self.normalize_email(email).lower()
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username: str, email: str, password: str = None, **extra_fields) -> 'User':
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_email_verified", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(username, email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Core custom user model extending AbstractBaseUser and PermissionsMixin.
    Uses UUID as the primary key.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(
        max_length=50,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^[a-zA-Z0-9_]{3,50}$',
                message='Username must be 3-50 characters, containing alphanumeric characters and underscores only.'
            )
        ]
    )
    email = models.EmailField(max_length=254, unique=True)
    display_name = models.CharField(max_length=100, blank=True)
    avatar_url = models.URLField(max_length=500, null=True, blank=True)
    bio = models.TextField(max_length=300, null=True, blank=True)
    country_code = models.CharField(max_length=2, null=True, blank=True)
    timezone = models.CharField(max_length=64, default="UTC")
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(null=True, blank=True)
    last_active = models.DateTimeField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    class Meta:
        db_table = "auth_user"
        indexes = [
            models.Index(fields=["last_active"]),
            models.Index(fields=["country_code"]),
        ]

    def save(self, *args, **kwargs):
        self.email = self.email.lower()
        if not self.display_name:
            self.display_name = self.username
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.username


class RefreshToken(models.Model):
    """Registry to keep track of issued JWT refresh tokens.
    Enables single-token validation, token rotation, and invalidation.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="refresh_tokens")
    token_hash = models.CharField(max_length=64, unique=True)
    family_id = models.UUIDField(default=uuid.uuid4)
    is_revoked = models.BooleanField(default=False)
    issued_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    user_agent = models.CharField(max_length=500, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = "auth_refreshtoken"
        indexes = [
            models.Index(fields=["token_hash"]),
            models.Index(fields=["user", "is_revoked"]),
            models.Index(
                fields=["expires_at"],
                condition=models.Q(is_revoked=False),
                name="idx_refresh_active_expiry"
            ),
        ]

    def is_expired(self) -> bool:
        return timezone.now() > self.expires_at


class PasswordReset(models.Model):
    """Store time-limited cryptographically secure password reset tokens."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="password_resets")
    token_hash = models.CharField(max_length=64, unique=True)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = "auth_passwordreset"

    def is_expired(self) -> bool:
        return timezone.now() > self.expires_at


class LoginAttempt(models.Model):
    """Keeps track of failed and successful login attempts for rate-limiting and audit logging."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username_attempted = models.CharField(max_length=254)
    ip_address = models.GenericIPAddressField()
    user_agent = models.CharField(max_length=500, null=True, blank=True)
    was_successful = models.BooleanField(default=False)
    failure_reason = models.CharField(max_length=50, null=True, blank=True)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "auth_loginattempt"
        indexes = [
            models.Index(fields=["ip_address", "attempted_at"]),
            models.Index(fields=["username_attempted", "attempted_at"]),
        ]

import uuid
from django.db import models
from django.conf import settings


class ThemePreference(models.TextChoices):
    DARK = "dark", "Dark"
    LIGHT = "light", "Light"
    SYSTEM = "system", "System"


class UserProfile(models.Model):
    """Stores metadata, UI settings, and social links associated with a user."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )
    preferred_language = models.CharField(max_length=10, default="en")
    theme_preference = models.CharField(
        max_length=20,
        choices=ThemePreference.choices,
        default=ThemePreference.DARK
    )
    email_notifications = models.BooleanField(default=True)
    public_profile = models.BooleanField(default=True)
    show_on_leaderboard = models.BooleanField(default=True)
    github_url = models.URLField(max_length=200, null=True, blank=True)
    linkedin_url = models.URLField(max_length=200, null=True, blank=True)
    website_url = models.URLField(max_length=200, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "auth_userprofile"

    def __str__(self) -> str:
        return f"{self.user.username}'s Profile"

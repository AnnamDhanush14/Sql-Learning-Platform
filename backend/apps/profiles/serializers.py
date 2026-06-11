from rest_framework import serializers
from apps.profiles.models import UserProfile, ThemePreference
from django.contrib.auth import get_user_model

User = get_user_model()


class UserProfileSerializer(serializers.Serializer):
    """Combines fields from User and UserProfile models to expose a single unified representation."""
    # User Model Fields
    username = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    display_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    avatar_url = serializers.URLField(required=False, allow_null=True, allow_blank=True)
    bio = serializers.CharField(max_length=300, required=False, allow_blank=True, allow_null=True)
    country_code = serializers.CharField(max_length=2, required=False, allow_blank=True, allow_null=True)
    timezone = serializers.CharField(max_length=64, required=False)

    # UserProfile Model Fields
    preferred_language = serializers.CharField(max_length=10, required=False)
    theme_preference = serializers.ChoiceField(choices=ThemePreference.choices, required=False)
    email_notifications = serializers.BooleanField(required=False)
    public_profile = serializers.BooleanField(required=False)
    show_on_leaderboard = serializers.BooleanField(required=False)
    github_url = serializers.URLField(required=False, allow_null=True, allow_blank=True)
    linkedin_url = serializers.URLField(required=False, allow_null=True, allow_blank=True)
    website_url = serializers.URLField(required=False, allow_null=True, allow_blank=True)

    def to_representation(self, instance) -> dict:
        # instance can be a User or a dict containing both User and UserProfile
        if isinstance(instance, dict):
            user = instance.get("user")
            profile = instance.get("profile")
        else:
            # If a single User object is passed
            user = instance
            profile = getattr(user, "profile", None)

        ret = {
            "username": user.username,
            "email": user.email,
            "display_name": user.display_name,
            "avatar_url": user.avatar_url,
            "bio": user.bio,
            "country_code": user.country_code,
            "timezone": user.timezone,
        }

        if profile:
            ret.update({
                "preferred_language": profile.preferred_language,
                "theme_preference": profile.theme_preference,
                "email_notifications": profile.email_notifications,
                "public_profile": profile.public_profile,
                "show_on_leaderboard": profile.show_on_leaderboard,
                "github_url": profile.github_url,
                "linkedin_url": profile.linkedin_url,
                "website_url": profile.website_url,
            })
        else:
            # Set default keys if profile is missing
            ret.update({
                "preferred_language": "en",
                "theme_preference": "dark",
                "email_notifications": True,
                "public_profile": True,
                "show_on_leaderboard": True,
                "github_url": None,
                "linkedin_url": None,
                "website_url": None,
            })

        return ret

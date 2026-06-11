from typing import Dict, Any, Tuple
from django.db import transaction
from django.conf import settings
from apps.profiles.models import UserProfile

# Typings import to prevent hard dependency on authentication model
from django.contrib.auth import get_user_model
User = get_user_model()


class ProfileService:
    """Coordinates updates across User and UserProfile tables in atomic transactions."""

    @classmethod
    def get_user_profile(cls, user: User) -> Tuple[User, UserProfile]:
        """Retrieves user object and associated profile, creating the profile if missing."""
        profile, _ = UserProfile.objects.get_or_create(user=user)
        return user, profile

    @classmethod
    @transaction.atomic
    def update_user_profile(cls, user: User, data: Dict[str, Any]) -> Tuple[User, UserProfile]:
        """Updates user details (bio, avatar, display name, timezone) and profile preferences atomically."""
        user, profile = cls.get_user_profile(user)

        # 1. Update User attributes if present in payload
        user_fields = ["display_name", "avatar_url", "bio", "country_code", "timezone"]
        user_updated = False
        for field in user_fields:
            if field in data:
                setattr(user, field, data[field])
                user_updated = True
        
        if user_updated:
            # Full validation before saving
            user.full_clean()
            user.save()

        # 2. Update UserProfile preference attributes
        profile_fields = [
            "preferred_language",
            "theme_preference",
            "email_notifications",
            "public_profile",
            "show_on_leaderboard",
            "github_url",
            "linkedin_url",
            "website_url"
        ]
        profile_updated = False
        for field in profile_fields:
            if field in data:
                setattr(profile, field, data[field])
                profile_updated = True

        if profile_updated:
            profile.full_clean()
            profile.save()

        return user, profile

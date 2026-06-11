from django.contrib import admin
from apps.profiles.models import UserProfile


class UserProfileAdmin(admin.ModelAdmin):
    """Admin representation of UserProfile preferences."""
    list_display = (
        "user",
        "theme_preference",
        "preferred_language",
        "public_profile",
        "show_on_leaderboard",
        "updated_at"
    )
    list_filter = ("theme_preference", "public_profile", "show_on_leaderboard")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("created_at", "updated_at")


admin.site.register(UserProfile, UserProfileAdmin)

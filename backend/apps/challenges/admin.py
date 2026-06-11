from django.contrib import admin
from apps.challenges.models import DailyChallenge, UserChallengeProgress, ChallengeCompletion


class DailyChallengeAdmin(admin.ModelAdmin):
    """Admin configuration displaying daily challenge targets and rewards settings."""
    list_display = (
        "date",
        "title",
        "challenge_type",
        "target_level",
        "target_value",
        "xp_reward",
        "coin_reward",
        "created_at"
    )
    list_filter = ("challenge_type", "date")
    search_fields = ("title", "description")
    ordering = ("-date",)


class UserChallengeProgressAdmin(admin.ModelAdmin):
    """Admin panel displaying active progress thresholds for single user daily challenges."""
    list_display = (
        "user",
        "daily_challenge",
        "current_value",
        "is_completed",
        "completed_at",
        "updated_at"
    )
    list_filter = ("is_completed", "completed_at")
    search_fields = ("user__username", "user__email", "daily_challenge__title")
    readonly_fields = ("updated_at",)


class ChallengeCompletionAdmin(admin.ModelAdmin):
    """Admin display representing historical completions ledger entries."""
    list_display = (
        "user",
        "daily_challenge",
        "streak_count",
        "xp_awarded",
        "coin_awarded",
        "completed_at"
    )
    list_filter = ("completed_at",)
    search_fields = ("user__username", "user__email", "daily_challenge__title")
    readonly_fields = ("completed_at", "user", "daily_challenge", "streak_count", "xp_awarded", "coin_awarded")

    def has_add_permission(self, request, obj=None) -> bool:
        return False


admin.site.register(DailyChallenge, DailyChallengeAdmin)
admin.site.register(UserChallengeProgress, UserChallengeProgressAdmin)
admin.site.register(ChallengeCompletion, ChallengeCompletionAdmin)

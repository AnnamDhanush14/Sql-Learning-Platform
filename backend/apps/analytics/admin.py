from django.contrib import admin
from apps.analytics.models import (
    UserAnalytics,
    DailyActivity,
    LearningSession,
    HintAnalytics,
    TutorAnalytics,
    LevelAnalytics,
    ChallengeAnalytics
)


@admin.register(UserAnalytics)
class UserAnalyticsAdmin(admin.ModelAdmin):
    """Admin configuration for aggregated user analytics profile summary."""
    list_display = ["id", "user", "platform_level", "levels_completed", "challenges_completed", "current_streak", "updated_at"]
    list_filter = ["updated_at"]
    search_fields = ["user__username", "user__email"]
    readonly_fields = ["updated_at"]

    def platform_level(self, obj) -> int:
        return obj.user.wallet.platform_level if hasattr(obj.user, "wallet") else 1
    platform_level.short_description = "Level"


@admin.register(DailyActivity)
class DailyActivityAdmin(admin.ModelAdmin):
    """Admin configuration for daily activity log buckets."""
    list_display = ["id", "user", "date", "queries_executed", "levels_completed", "xp_earned", "coins_earned"]
    list_filter = ["date"]
    search_fields = ["user__username", "user__email"]


@admin.register(LearningSession)
class LearningSessionAdmin(admin.ModelAdmin):
    """Admin configuration for user active learning sessions."""
    list_display = ["id", "user", "start_time", "end_time", "duration_seconds", "levels_completed", "is_active"]
    list_filter = ["is_active", "start_time"]
    search_fields = ["user__username"]


@admin.register(HintAnalytics)
class HintAnalyticsAdmin(admin.ModelAdmin):
    """Admin configuration for user hint requests audit logs."""
    list_display = ["id", "user", "level", "tier", "coins_spent", "xp_penalized", "used_at"]
    list_filter = ["tier", "used_at"]
    search_fields = ["user__username", "level__title"]
    readonly_fields = ["used_at"]


@admin.register(TutorAnalytics)
class TutorAnalyticsAdmin(admin.ModelAdmin):
    """Admin configuration for Socratic tutoring session aggregates."""
    list_display = ["id", "user", "conversation_id", "message_count", "tokens_used", "last_interaction"]
    list_filter = ["last_interaction"]
    search_fields = ["user__username", "conversation_id"]
    readonly_fields = ["last_interaction"]


@admin.register(LevelAnalytics)
class LevelAnalyticsAdmin(admin.ModelAdmin):
    """Admin configuration for level attempts analytics."""
    list_display = ["id", "level", "total_attempts", "successful_attempts", "average_attempts_to_solve", "average_solve_time_seconds"]
    search_fields = ["level__title"]


@admin.register(ChallengeAnalytics)
class ChallengeAnalyticsAdmin(admin.ModelAdmin):
    """Admin configuration for daily challenge global analytics."""
    list_display = ["id", "daily_challenge", "total_participants", "total_completions", "completion_rate"]
    search_fields = ["daily_challenge__title"]

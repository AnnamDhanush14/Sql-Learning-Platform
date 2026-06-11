from django.contrib import admin
from apps.progress.models import UserProgress, LevelAttempt, HintUsage, LevelCompletion


class UserProgressAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "current_level",
        "current_arc",
        "completion_percentage",
        "total_attempts",
        "correct_attempts",
        "last_activity"
    )
    list_filter = ("completion_percentage", "last_activity")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("created_at", "updated_at", "last_activity")


class LevelAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "level", "is_correct", "execution_time_ms", "attempted_at")
    list_filter = ("is_correct", "attempted_at")
    search_fields = ("user__username", "level__title", "sql_query")
    readonly_fields = ("user", "level", "sql_query", "is_correct", "execution_time_ms", "attempted_at")


class HintUsageAdmin(admin.ModelAdmin):
    list_display = ("user", "level", "hint", "tier_revealed", "coins_spent", "xp_penalized", "revealed_at")
    list_filter = ("tier_revealed", "revealed_at")
    search_fields = ("user__username", "level__title")
    readonly_fields = ("user", "level", "hint", "tier_revealed", "coins_spent", "xp_penalized", "revealed_at")


class LevelCompletionAdmin(admin.ModelAdmin):
    list_display = ("user", "level", "is_completed", "first_completed_at", "best_solve_time_seconds", "completed_without_hints")
    list_filter = ("is_completed", "completed_without_hints", "first_completed_at")
    search_fields = ("user__username", "level__title")
    readonly_fields = ("user", "level", "first_completed_at", "created_at", "updated_at")


admin.site.register(UserProgress, UserProgressAdmin)
admin.site.register(LevelAttempt, LevelAttemptAdmin)
admin.site.register(HintUsage, HintUsageAdmin)
admin.site.register(LevelCompletion, LevelCompletionAdmin)

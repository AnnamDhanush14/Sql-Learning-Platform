from django.contrib import admin
from apps.achievements.models import (
    Achievement,
    UserAchievement,
    Badge,
    UserBadge,
    AchievementProgress
)


class AchievementAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "slug",
        "category",
        "trigger_type",
        "trigger_threshold",
        "xp_reward",
        "coin_reward",
        "is_secret",
        "is_active"
    )
    list_filter = ("category", "trigger_type", "is_secret", "is_active")
    search_fields = ("name", "description", "slug")
    ordering = ("display_order", "name")


class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ("user", "achievement", "earned_at", "xp_awarded", "coin_awarded")
    list_filter = ("earned_at",)
    search_fields = ("user__username", "user__email", "achievement__name")
    readonly_fields = ("user", "achievement", "earned_at", "xp_awarded", "coin_awarded", "trigger_context")

    def has_add_permission(self, request, obj=None) -> bool:
        return False


class BadgeAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "tier", "category", "is_arc_badge", "is_active")
    list_filter = ("tier", "is_arc_badge", "is_active")
    search_fields = ("name", "slug")


class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ("user", "badge", "is_displayed", "display_slot", "earned_at")
    list_filter = ("is_displayed", "earned_at")
    search_fields = ("user__username", "badge__name")
    readonly_fields = ("user", "badge", "earned_at")

    def has_add_permission(self, request, obj=None) -> bool:
        return False


class AchievementProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "achievement", "current_value", "target_value", "is_unlocked", "updated_at")
    list_filter = ("is_unlocked", "updated_at")
    search_fields = ("user__username", "achievement__name")
    readonly_fields = ("user", "achievement", "updated_at")

    def has_add_permission(self, request, obj=None) -> bool:
        return False


admin.site.register(Achievement, AchievementAdmin)
admin.site.register(UserAchievement, UserAchievementAdmin)
admin.site.register(Badge, BadgeAdmin)
admin.site.register(UserBadge, UserBadgeAdmin)
admin.site.register(AchievementProgress, AchievementProgressAdmin)

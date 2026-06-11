from django.contrib import admin
from apps.notifications.models import Notification, NotificationPreference, NotificationDeliveryLog


class NotificationDeliveryLogInline(admin.TabularInline):
    model = NotificationDeliveryLog
    extra = 0
    readonly_fields = ["delivery_channel", "status", "delivered_at", "error_message"]
    can_delete = False


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Admin configurations for managing in-app user notifications."""
    list_display = ["id", "user", "notification_type", "title", "is_read", "is_dismissed", "created_at"]
    list_filter = ["notification_type", "is_read", "is_dismissed", "created_at"]
    search_fields = ["user__username", "user__email", "title", "message"]
    readonly_fields = ["created_at", "read_at"]
    inlines = [NotificationDeliveryLogInline]


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    """Admin configurations for auditing user notification preferences settings."""
    list_display = ["id", "user", "level_completed", "achievement_unlocked", "badge_earned", "daily_challenge_ready", "updated_at"]
    list_filter = ["level_completed", "achievement_unlocked", "badge_earned", "daily_challenge_ready", "updated_at"]
    search_fields = ["user__username", "user__email"]
    readonly_fields = ["updated_at"]


@admin.register(NotificationDeliveryLog)
class NotificationDeliveryLogAdmin(admin.ModelAdmin):
    """Admin configurations for auditing notification delivery logs."""
    list_display = ["id", "notification", "delivery_channel", "status", "delivered_at"]
    list_filter = ["delivery_channel", "status", "delivered_at"]
    search_fields = ["notification__user__username", "notification__title", "error_message"]
    readonly_fields = ["delivered_at"]

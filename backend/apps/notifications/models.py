import uuid
from django.db import models
from django.conf import settings


class NotificationType(models.TextChoices):
    LEVEL_COMPLETED = "level_completed", "Level Completed"
    ACHIEVEMENT_UNLOCKED = "achievement_unlocked", "Achievement Unlocked"
    BADGE_EARNED = "badge_earned", "Badge Earned"
    DAILY_CHALLENGE_READY = "daily_challenge_ready", "Daily Challenge Ready"
    DAILY_CHALLENGE_COMPLETED = "daily_challenge_completed", "Daily Challenge Completed"
    STREAK_MILESTONE = "streak_milestone", "Streak Milestone"
    LEADERBOARD_RANK_CHANGE = "leaderboard_rank_change", "Leaderboard Rank Change"
    XP_REWARD = "xp_reward", "XP Reward"
    COIN_REWARD = "coin_reward", "Coin Reward"
    AI_TUTOR_RECOMMENDATION = "ai_tutor_recommendation", "AI Tutor Recommendation"


class Notification(models.Model):
    """Represents an in-app notification sent to a specific user."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications"
    )
    notification_type = models.CharField(
        max_length=50,
        choices=NotificationType.choices
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    payload = models.JSONField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    is_dismissed = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications_notification"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["user", "is_read", "is_dismissed", "-created_at"],
                name="idx_notif_user_unread_opt"
            ),
            models.Index(
                fields=["user", "-created_at"],
                name="idx_notif_user_all_opt"
            ),
        ]

    def __str__(self) -> str:
        status = "Read" if self.is_read else "Unread"
        return f"{self.user.username} - {self.title} ({status})"


class NotificationPreference(models.Model):
    """Stores user preferences for opting out or in of specific notification types."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_preferences"
    )
    # Preferences mapping to each notification type
    level_completed = models.BooleanField(default=True)
    achievement_unlocked = models.BooleanField(default=True)
    badge_earned = models.BooleanField(default=True)
    daily_challenge_ready = models.BooleanField(default=True)
    daily_challenge_completed = models.BooleanField(default=True)
    streak_milestone = models.BooleanField(default=True)
    leaderboard_rank_change = models.BooleanField(default=True)
    xp_reward = models.BooleanField(default=True)
    coin_reward = models.BooleanField(default=True)
    ai_tutor_recommendation = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "notifications_preference"

    def __str__(self) -> str:
        return f"{self.user.username}'s Notification Preferences"


class NotificationDeliveryLog(models.Model):
    """Audit log tracking delivery details of notifications."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name="delivery_logs"
    )
    delivery_channel = models.CharField(max_length=20, default="in_app")
    status = models.CharField(max_length=20, default="delivered")  # e.g., delivered, failed
    delivered_at = models.DateTimeField(auto_now_add=True)
    error_message = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "notifications_deliverylog"
        ordering = ["-delivered_at"]

    def __str__(self) -> str:
        return f"Log {self.id} for Notification {self.notification.id} ({self.status})"

from rest_framework import serializers
from apps.notifications.models import Notification, NotificationPreference


class NotificationSerializer(serializers.ModelSerializer):
    """Formats notifications information details for output lists."""
    notification_id = serializers.UUIDField(source="id", read_only=True)

    class Meta:
        model = Notification
        fields = [
            "notification_id",
            "notification_type",
            "title",
            "message",
            "payload",
            "is_read",
            "read_at",
            "created_at"
        ]
        read_only_fields = fields


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    """Maps and validates user preference toggles configurations."""
    class Meta:
        model = NotificationPreference
        fields = [
            "level_completed",
            "achievement_unlocked",
            "badge_earned",
            "daily_challenge_ready",
            "daily_challenge_completed",
            "streak_milestone",
            "leaderboard_rank_change",
            "xp_reward",
            "coin_reward",
            "ai_tutor_recommendation"
        ]

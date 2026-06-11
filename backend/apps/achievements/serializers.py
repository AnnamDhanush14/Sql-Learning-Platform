from rest_framework import serializers
from apps.achievements.models import (
    Achievement,
    UserAchievement,
    Badge,
    UserBadge,
    AchievementProgress
)


class AchievementSerializer(serializers.ModelSerializer):
    """Serializes the core Achievement catalog metadata.
    Redacts name and description if it is a secret achievement that hasn't been unlocked.
    """
    class Meta:
        model = Achievement
        fields = [
            "id", "slug", "name", "description", "icon_name",
            "badge_color_hex", "category", "trigger_type",
            "trigger_threshold", "xp_reward", "coin_reward", "is_secret"
        ]

    def to_representation(self, instance) -> dict:
        ret = super().to_representation(instance)
        # Check context if we want to redact secret achievements
        # If the user has not unlocked this secret achievement, we redact details
        request = self.context.get("request")
        if request and instance.is_secret:
            unlocked = UserAchievement.objects.filter(
                user=request.user,
                achievement=instance
            ).exists()
            if not unlocked:
                ret["name"] = "Secret Achievement"
                ret["description"] = "Complete hidden objectives to unlock."
                ret["icon_name"] = "lock"
        return ret


class UserAchievementSerializer(serializers.ModelSerializer):
    """Serializes user earned accomplishments list."""
    achievement = AchievementSerializer(read_only=True)

    class Meta:
        model = UserAchievement
        fields = ["id", "achievement", "earned_at", "trigger_context"]
        read_only_fields = fields


class BadgeSerializer(serializers.ModelSerializer):
    """Serializes Badge details catalog."""
    class Meta:
        model = Badge
        fields = ["id", "slug", "name", "description", "icon_name", "tier", "category", "is_arc_badge"]
        read_only_fields = fields


class UserBadgeSerializer(serializers.ModelSerializer):
    """Serializes user earned badge collection."""
    badge = BadgeSerializer(read_only=True)

    class Meta:
        model = UserBadge
        fields = ["id", "badge", "is_displayed", "display_slot", "earned_at"]


class AchievementProgressSerializer(serializers.ModelSerializer):
    """Serializes active user progress towards specific achievement milestones."""
    achievement = AchievementSerializer(read_only=True)

    class Meta:
        model = AchievementProgress
        fields = ["id", "achievement", "current_value", "target_value", "is_unlocked", "updated_at"]
        read_only_fields = fields

from rest_framework import serializers
from apps.levels.serializers import LevelListSerializer
from apps.challenges.models import DailyChallenge, UserChallengeProgress, ChallengeCompletion


class DailyChallengeSerializer(serializers.ModelSerializer):
    """Serializes the DailyChallenge metadata, preloading details for any target level."""
    target_level = LevelListSerializer(read_only=True)

    class Meta:
        model = DailyChallenge
        fields = [
            "id", "date", "challenge_type", "target_level", "target_value",
            "xp_reward", "coin_reward", "title", "description"
        ]
        read_only_fields = fields


class UserChallengeProgressSerializer(serializers.ModelSerializer):
    """Serializes a user's progress toward the daily challenge."""
    daily_challenge = DailyChallengeSerializer(read_only=True)

    class Meta:
        model = UserChallengeProgress
        fields = [
            "id", "daily_challenge", "current_value", "is_completed",
            "completed_at", "updated_at"
        ]
        read_only_fields = fields


class ChallengeCompletionSerializer(serializers.ModelSerializer):
    """Serializes the details of a completed daily challenge logged in the history."""
    daily_challenge = DailyChallengeSerializer(read_only=True)

    class Meta:
        model = ChallengeCompletion
        fields = [
            "id", "daily_challenge", "completed_at", "streak_count",
            "xp_awarded", "coin_awarded"
        ]
        read_only_fields = fields

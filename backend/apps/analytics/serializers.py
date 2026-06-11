from rest_framework import serializers
from apps.analytics.models import UserAnalytics, DailyActivity, LearningSession


class UserAnalyticsSerializer(serializers.ModelSerializer):
    """Formats aggregated metrics and statistics fields."""
    class Meta:
        model = UserAnalytics
        fields = [
            "total_sessions",
            "total_time_spent",
            "levels_completed",
            "challenges_completed",
            "achievements_earned",
            "current_streak",
            "longest_streak",
            "average_attempts_per_level",
            "first_try_success_rate",
            "hint_usage_rate",
            "average_completion_time",
            "tutor_sessions",
            "tutor_messages",
            "hints_requested",
            "recommendations_generated",
            "completion_rate",
            "streak_rate",
            "best_rank",
            "average_rank"
        ]


class DailyActivitySerializer(serializers.ModelSerializer):
    """Formats daily active timelines metrics logs."""
    class Meta:
        model = DailyActivity
        fields = [
            "date",
            "active_time_seconds",
            "queries_executed",
            "levels_completed",
            "xp_earned",
            "coins_earned"
        ]


class LearningSessionSerializer(serializers.ModelSerializer):
    """Formats users learning session logs details."""
    session_id = serializers.UUIDField(source="id", read_only=True)

    class Meta:
        model = LearningSession
        fields = [
            "session_id",
            "start_time",
            "end_time",
            "duration_seconds",
            "levels_attempted",
            "levels_completed",
            "is_active"
        ]

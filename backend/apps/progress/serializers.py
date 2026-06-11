from rest_framework import serializers
from apps.progress.models import UserProgress, LevelAttempt, HintUsage, LevelCompletion


class UserProgressResponseSerializer(serializers.ModelSerializer):
    """Serializes core UserProgress profile details."""
    class Meta:
        model = UserProgress
        fields = [
            "completion_percentage",
            "total_attempts",
            "correct_attempts",
            "hints_used_count",
            "last_activity"
        ]
        read_only_fields = fields


class CurrentLevelProgressSerializer(serializers.ModelSerializer):
    """Presents current navigation targets (Level, Arc, Phase) for the active user."""
    current_level_id = serializers.IntegerField(source="current_level.id", allow_null=True)
    current_level_title = serializers.CharField(source="current_level.title", allow_null=True)
    current_arc_name = serializers.CharField(source="current_arc.name", allow_null=True)
    current_phase_name = serializers.CharField(source="current_phase.name", allow_null=True)

    class Meta:
        model = UserProgress
        fields = [
            "current_level_id",
            "current_level_title",
            "current_arc_name",
            "current_phase_name"
        ]
        read_only_fields = fields


class CompletionStatisticsSerializer(serializers.Serializer):
    """Aggregates completion statistics metrics."""
    total_completed = serializers.IntegerField()
    completed_without_hints = serializers.IntegerField()
    first_try_completions = serializers.IntegerField()
    accuracy_percentage = serializers.FloatField()


class LevelAttemptSerializer(serializers.ModelSerializer):
    """Serializes user level attempts history."""
    level_title = serializers.CharField(source="level.title", read_only=True)

    class Meta:
        model = LevelAttempt
        fields = [
            "id",
            "level",
            "level_title",
            "sql_query",
            "is_correct",
            "execution_time_ms",
            "attempted_at"
        ]
        read_only_fields = fields


class HintUsageSerializer(serializers.ModelSerializer):
    """Serializes historical unlocked hint details."""
    level_title = serializers.CharField(source="level.title", read_only=True)

    class Meta:
        model = HintUsage
        fields = [
            "id",
            "level",
            "level_title",
            "tier_revealed",
            "coins_spent",
            "xp_penalized",
            "revealed_at"
        ]
        read_only_fields = fields

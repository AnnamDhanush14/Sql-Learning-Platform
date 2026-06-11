from rest_framework import serializers
from apps.levels.models import Arc, Phase, Level, LevelSchema, LevelHint


class ArcSerializer(serializers.ModelSerializer):
    """Serializes core Campaign Arc properties."""
    class Meta:
        model = Arc
        fields = [
            "id", "name", "slug", "subtitle", "story_setting",
            "description", "difficulty_label", "level_range_start",
            "level_range_end", "icon_name", "color_hex"
        ]


class PhaseSerializer(serializers.ModelSerializer):
    """Serializes Phase details within campaign arcs."""
    class Meta:
        model = Phase
        fields = [
            "id", "arc", "name", "slug", "description",
            "theme", "phase_number", "level_range_start",
            "level_range_end"
        ]


class LevelListSerializer(serializers.ModelSerializer):
    """Minimal serializer representing Levels in listings maps."""
    class Meta:
        model = Level
        fields = [
            "id", "title", "slug", "difficulty", "difficulty_label",
            "is_boss_level", "sql_category", "xp_reward", "coin_reward"
        ]


class LevelSchemaSerializer(serializers.ModelSerializer):
    """Serializes schema tables and columns definition schemas."""
    class Meta:
        model = LevelSchema
        fields = [
            "table_name", "display_order", "column_definitions",
            "sample_data", "row_count_actual", "description"
        ]


class LevelDetailSerializer(serializers.ModelSerializer):
    """Full detail representation of a Level, preloading schema structures."""
    schemas = LevelSchemaSerializer(many=True, read_only=True)
    hints_count = serializers.SerializerMethodField()

    class Meta:
        model = Level
        fields = [
            "id", "arc", "phase", "title", "slug", "subtitle",
            "story_scenario", "question_text", "learning_objective",
            "difficulty", "difficulty_label", "is_boss_level",
            "sql_category", "sql_concepts_covered", "xp_reward",
            "coin_reward", "time_limit_seconds", "dataset_theme",
            "completion_message", "schemas", "hints_count"
        ]

    def get_hints_count(self, obj: Level) -> int:
        return obj.hints.count()


class LevelHintSerializer(serializers.ModelSerializer):
    """Serializes revealed level hints."""
    class Meta:
        model = LevelHint
        fields = [
            "id", "level", "tier", "hint_text", "is_ai_generated",
            "xp_penalty", "coin_cost"
        ]


class HintRevealRequestSerializer(serializers.Serializer):
    """Validates parameters when a user requests to reveal a level hint."""
    tier = serializers.IntegerField(min_value=1, max_value=3)
    use_coins = serializers.BooleanField(default=False)

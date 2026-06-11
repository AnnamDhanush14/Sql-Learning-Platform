from rest_framework import serializers
from apps.ai_tutor.models import AIConversation, AIMessage, HintRequest, QueryAnalysis, LearningRecommendation


class AIConversationRequestSerializer(serializers.Serializer):
    """Validates level session initialization parameters."""
    level_id = serializers.IntegerField(required=True)
    model = serializers.CharField(required=False, default="llama3")


class AIMessageSerializer(serializers.ModelSerializer):
    """Serializes conversation history messages logs."""
    class Meta:
        model = AIMessage
        fields = ["role", "content", "created_at"]


class AIConversationResponseSerializer(serializers.ModelSerializer):
    """Formats conversation metadata and nested message logs history."""
    conversation_id = serializers.UUIDField(source="id")
    message_history = AIMessageSerializer(source="messages", many=True, read_only=True)

    class Meta:
        model = AIConversation
        fields = ["conversation_id", "level_id", "message_history", "model_used", "backend_used", "started_at"]


class AIChatRequestSerializer(serializers.Serializer):
    """Validates message chat payload sent by user."""
    conversation_id = serializers.UUIDField(required=True)
    message = serializers.CharField(required=True, max_length=5000)
    model = serializers.CharField(required=False, allow_blank=True, allow_null=True)


class AIChatResponseSerializer(serializers.ModelSerializer):
    """Formats AI Socratic reply back to client."""
    reply = serializers.CharField(source="content")

    class Meta:
        model = AIMessage
        fields = ["id", "reply", "tokens_used", "response_time_ms", "created_at"]


class AIHintRequestSerializer(serializers.Serializer):
    """Validates input arguments for progressive hints generation."""
    level_id = serializers.IntegerField(required=True)
    tier = serializers.IntegerField(required=True, min_value=1, max_value=3)
    unlock_method = serializers.ChoiceField(
        choices=HintRequest.UnlockMethod.choices,
        default=HintRequest.UnlockMethod.FREE
    )
    model = serializers.CharField(required=False, default="llama3")


class AIHintResponseSerializer(serializers.ModelSerializer):
    """Maps progressive hint request output schema."""
    hint_text = serializers.CharField(source="hint_text_at_reveal")
    xp_penalty_applied = serializers.IntegerField(source="xp_penalized")
    coins_deducted = serializers.IntegerField(source="coins_spent")

    class Meta:
        model = HintRequest
        fields = ["id", "level_id", "tier_revealed", "hint_text", "unlock_method", "xp_penalty_applied", "coins_deducted", "requested_at"]


class AIQueryAnalysisRequestSerializer(serializers.Serializer):
    """Validates sandbox submission analysis request payload."""
    submission_id = serializers.UUIDField(required=True)
    conversation_id = serializers.UUIDField(required=False, allow_null=True)
    model = serializers.CharField(required=False, default="llama3")


class AIQueryAnalysisResponseSerializer(serializers.ModelSerializer):
    """Maps structured socratic error explanation metrics response."""
    analysis = serializers.CharField(source="ai_explanation")
    guiding_question = serializers.CharField(source="ai_guiding_question")

    class Meta:
        model = QueryAnalysis
        fields = ["id", "submission_id", "analysis", "guiding_question", "model_used", "response_time_ms", "created_at"]


class AILearningRecommendationResponseSerializer(serializers.ModelSerializer):
    """Maps dynamic syllabus concept suggestions data."""
    recommendation_id = serializers.UUIDField(source="id")

    class Meta:
        model = LearningRecommendation
        fields = ["recommendation_id", "concept_name", "difficulty", "reasoning", "is_completed", "created_at"]

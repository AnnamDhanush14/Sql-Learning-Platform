from django.contrib import admin
from apps.ai_tutor.models import AIConversation, AIMessage, HintRequest, QueryAnalysis, LearningRecommendation


class AIMessageInline(admin.TabularInline):
    model = AIMessage
    extra = 0
    readonly_fields = ["role", "content", "tokens_used", "response_time_ms", "created_at"]
    can_delete = False


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    """Admin configuration for AI tutor conversations sessions."""
    list_display = ["id", "user", "level", "model_used", "backend_used", "message_count", "tokens_used", "is_active", "started_at"]
    list_filter = ["is_active", "backend_used", "model_used", "started_at"]
    search_fields = ["user__username", "user__email", "level__title"]
    readonly_fields = ["started_at", "last_message_at"]
    inlines = [AIMessageInline]


@admin.register(AIMessage)
class AIMessageAdmin(admin.ModelAdmin):
    """Admin configuration for message log details."""
    list_display = ["id", "conversation", "user", "role", "tokens_used", "response_time_ms", "created_at"]
    list_filter = ["role", "created_at"]
    search_fields = ["user__username", "conversation__id", "content"]
    readonly_fields = ["created_at"]


@admin.register(HintRequest)
class HintRequestAdmin(admin.ModelAdmin):
    """Admin configuration for progressive hint reveal tracking logs."""
    list_display = ["id", "user", "level", "tier_revealed", "unlock_method", "coins_spent", "xp_penalized", "requested_at"]
    list_filter = ["tier_revealed", "unlock_method", "requested_at"]
    search_fields = ["user__username", "level__title", "hint_text_at_reveal"]
    readonly_fields = ["requested_at"]


@admin.register(QueryAnalysis)
class QueryAnalysisAdmin(admin.ModelAdmin):
    """Admin configuration for mistake analysis feedback loops."""
    list_display = ["id", "user", "submission", "model_used", "response_time_ms", "tokens_used", "was_helpful", "created_at"]
    list_filter = ["model_used", "was_helpful", "created_at"]
    search_fields = ["user__username", "analyzed_sql", "ai_explanation"]
    readonly_fields = ["created_at"]


@admin.register(LearningRecommendation)
class LearningRecommendationAdmin(admin.ModelAdmin):
    """Admin configuration for personalized curriculum recommendations."""
    list_display = ["id", "user", "concept_name", "difficulty", "is_completed", "created_at"]
    list_filter = ["difficulty", "is_completed", "created_at"]
    search_fields = ["user__username", "concept_name", "reasoning"]
    readonly_fields = ["created_at"]

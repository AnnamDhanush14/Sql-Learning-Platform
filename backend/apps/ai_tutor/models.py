import uuid
from django.db import models
from django.conf import settings
from apps.levels.models import Level, LevelHint
from apps.sandbox.models import QuerySubmission


class AIConversation(models.Model):
    """Represents an active or historic AI tutor conversation session for a user on a level."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ai_conversations"
    )
    level = models.ForeignKey(
        Level,
        on_delete=models.RESTRICT,
        related_name="ai_conversations"
    )
    model_used = models.CharField(max_length=50)
    backend_used = models.CharField(max_length=20)  # e.g., 'ollama' or 'groq'
    message_count = models.SmallIntegerField(default=0)
    tokens_used = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    started_at = models.DateTimeField(auto_now_add=True)
    last_message_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "ai_conversation"
        indexes = [
            models.Index(
                fields=["user", "level"],
                condition=models.Q(is_active=True),
                name="idx_conv_active"
            ),
        ]

    def __str__(self) -> str:
        return f"Conversation {self.id} - User {self.user.username} - Level {self.level.id}"


# Alias for compatibility with external references
TutorConversation = AIConversation


class AIMessage(models.Model):
    """Stores individual message logs within an AI conversation."""
    
    class Role(models.TextChoices):
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"
        SYSTEM = "system", "System"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        AIConversation,
        on_delete=models.CASCADE,
        related_name="messages"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    role = models.CharField(max_length=10, choices=Role.choices)
    content = models.TextField()
    tokens_used = models.IntegerField(null=True, blank=True)
    response_time_ms = models.IntegerField(null=True, blank=True)
    was_cached = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ai_message"
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["conversation", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"Message {self.id} - Role {self.role} in Conv {self.conversation.id}"


# Alias for compatibility with external references
TutorMessage = AIMessage


class HintRequest(models.Model):
    """Tracks snapshot metrics of hints revealed to a user on specific levels."""
    
    class UnlockMethod(models.TextChoices):
        FREE = "free", "Free"
        COIN_PURCHASE = "coin_purchase", "Coin Purchase"
        AI_SUGGEST = "ai_suggest", "AI Suggested"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hint_requests"
    )
    level = models.ForeignKey(
        Level,
        on_delete=models.RESTRICT,
        related_name="hint_requests"
    )
    hint = models.ForeignKey(
        LevelHint,
        on_delete=models.RESTRICT,
        related_name="ai_tutor_usages"
    )
    tier_revealed = models.SmallIntegerField()
    unlock_method = models.CharField(
        max_length=20,
        choices=UnlockMethod.choices
    )
    coins_spent = models.SmallIntegerField(default=0)
    xp_penalized = models.SmallIntegerField(default=0)
    hint_text_at_reveal = models.TextField()
    requested_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ai_hintrequest"
        indexes = [
            models.Index(fields=["user", "level", "-requested_at"]),
        ]

    def __str__(self) -> str:
        return f"HintRequest {self.id} - User {self.user.username} - Level {self.level.id} Tier {self.tier_revealed}"


class QueryAnalysis(models.Model):
    """Logs tutor explanations triggered on query execution mistakes."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="query_analyses"
    )
    submission = models.ForeignKey(
        QuerySubmission,
        on_delete=models.CASCADE,
        related_name="query_analyses"
    )
    conversation = models.ForeignKey(
        AIConversation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="query_analyses"
    )
    analyzed_sql = models.TextField()
    error_message = models.TextField(null=True, blank=True)
    ai_explanation = models.TextField()
    ai_guiding_question = models.TextField(null=True, blank=True)
    model_used = models.CharField(max_length=50)
    response_time_ms = models.IntegerField(null=True, blank=True)
    tokens_used = models.IntegerField(null=True, blank=True)
    was_helpful = models.BooleanField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ai_queryanalysis"

    def __str__(self) -> str:
        return f"QueryAnalysis {self.id} - User {self.user.username} - Submission {self.submission.id}"


class LearningRecommendation(models.Model):
    """Persists personalized curriculum recommendations generated from user mistakes history."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="learning_recommendations"
    )
    concept_name = models.CharField(max_length=100)
    difficulty = models.CharField(max_length=20)
    reasoning = models.TextField()
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ai_learningrecommendation"

    def __str__(self) -> str:
        return f"Recommendation {self.id} - User {self.user.username} - Concept {self.concept_name}"

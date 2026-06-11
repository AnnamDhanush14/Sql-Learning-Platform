import uuid
from django.db import models
from django.conf import settings
from apps.levels.models import Level
from apps.challenges.models import DailyChallenge


class UserAnalytics(models.Model):
    """Aggregated learning metrics and session statistics for a specific user."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="analytics"
    )
    # User Metrics
    total_sessions = models.IntegerField(default=0)
    total_time_spent = models.IntegerField(default=0)  # in seconds
    levels_completed = models.IntegerField(default=0)
    challenges_completed = models.IntegerField(default=0)
    achievements_earned = models.IntegerField(default=0)
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)

    # Learning Metrics
    average_attempts_per_level = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    first_try_success_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)  # percentage
    hint_usage_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)  # percentage/ratio
    average_completion_time = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)  # in seconds

    # Tutor Metrics
    tutor_sessions = models.IntegerField(default=0)
    tutor_messages = models.IntegerField(default=0)
    hints_requested = models.IntegerField(default=0)
    recommendations_generated = models.IntegerField(default=0)

    # Challenge Metrics
    completion_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    streak_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)

    # Leaderboard Metrics
    best_rank = models.IntegerField(default=0)
    average_rank = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "analytics_useranalytics"

    def __str__(self) -> str:
        return f"{self.user.username}'s Aggregated Analytics"


class DailyActivity(models.Model):
    """Aggregates user participation metrics per day."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="daily_activities"
    )
    date = models.DateField(db_index=True)
    active_time_seconds = models.IntegerField(default=0)
    queries_executed = models.IntegerField(default=0)
    levels_completed = models.IntegerField(default=0)
    xp_earned = models.IntegerField(default=0)
    coins_earned = models.IntegerField(default=0)

    class Meta:
        db_table = "analytics_dailyactivity"
        unique_together = [("user", "date")]
        ordering = ["-date"]

    def __str__(self) -> str:
        return f"{self.user.username} - Activity on {self.date}"


class LearningSession(models.Model):
    """Tracks active learning blocks completed by a user."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="learning_sessions"
    )
    start_time = models.DateTimeField(db_index=True)
    end_time = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.IntegerField(default=0)
    levels_attempted = models.IntegerField(default=0)
    levels_completed = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "analytics_learningsession"
        ordering = ["-start_time"]

    def __str__(self) -> str:
        return f"Session {self.id} for {self.user.username}"


class HintAnalytics(models.Model):
    """Tracks historical analytics for level hints used by users."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hint_analytics"
    )
    level = models.ForeignKey(
        Level,
        on_delete=models.CASCADE,
        related_name="hint_analytics"
    )
    tier = models.SmallIntegerField()
    coins_spent = models.IntegerField(default=0)
    xp_penalized = models.IntegerField(default=0)
    used_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "analytics_hintanalytics"
        ordering = ["-used_at"]

    def __str__(self) -> str:
        return f"Hint {self.tier} on Level {self.level.id} by {self.user.username}"


class TutorAnalytics(models.Model):
    """Tracks aggregates of AI conversation sessions."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tutor_analytics"
    )
    conversation_id = models.UUIDField(db_index=True)
    message_count = models.IntegerField(default=0)
    tokens_used = models.IntegerField(default=0)
    average_response_time_ms = models.IntegerField(default=0)
    last_interaction = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "analytics_tutoranalytics"

    def __str__(self) -> str:
        return f"Tutor stats for Conv {self.conversation_id}"


class LevelAnalytics(models.Model):
    """Global level statistics aggregating all student attempts."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    level = models.OneToOneField(
        Level,
        on_delete=models.CASCADE,
        related_name="analytics"
    )
    total_attempts = models.IntegerField(default=0)
    successful_attempts = models.IntegerField(default=0)
    average_attempts_to_solve = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    average_solve_time_seconds = models.IntegerField(default=0)
    hint_usage_count = models.IntegerField(default=0)
    first_try_successes = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "analytics_levelanalytics"

    def __str__(self) -> str:
        return f"Global stats for Level {self.level.id}"


class ChallengeAnalytics(models.Model):
    """Global challenge statistics aggregating completions."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    daily_challenge = models.OneToOneField(
        DailyChallenge,
        on_delete=models.CASCADE,
        related_name="analytics"
    )
    total_participants = models.IntegerField(default=0)
    total_completions = models.IntegerField(default=0)
    completion_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "analytics_challengeanalytics"

    def __str__(self) -> str:
        return f"Global stats for Challenge on {self.daily_challenge.date}"

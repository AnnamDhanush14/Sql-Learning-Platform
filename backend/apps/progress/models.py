import uuid
from django.db import models
from django.conf import settings
from apps.levels.models import Level, Arc, Phase, LevelHint


class UserProgress(models.Model):
    """Main profile-aggregated progress metrics tracking current state and overall completion stats."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="progress"
    )
    current_level = models.ForeignKey(
        Level,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="user_progress_current"
    )
    current_arc = models.ForeignKey(
        Arc,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="user_progress_current"
    )
    current_phase = models.ForeignKey(
        Phase,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="user_progress_current"
    )
    completion_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00
    )
    total_attempts = models.IntegerField(default=0)
    correct_attempts = models.IntegerField(default=0)
    hints_used_count = models.IntegerField(default=0)
    last_activity = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "progress_userprogress"

    def __str__(self) -> str:
        return f"{self.user.username} Progress Summary"


class LevelAttempt(models.Model):
    """Logs individual raw query submissions on specific levels."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="level_attempts"
    )
    level = models.ForeignKey(
        Level,
        on_delete=models.CASCADE,
        related_name="attempts"
    )
    sql_query = models.TextField()
    is_correct = models.BooleanField()
    execution_time_ms = models.IntegerField(null=True, blank=True)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "progress_levelattempt"
        ordering = ["-attempted_at"]

    def __str__(self) -> str:
        status = "Correct" if self.is_correct else "Incorrect"
        return f"{self.user.username} - Level {self.level.id} ({status})"


class HintUsage(models.Model):
    """Stores history of revealed hints for tracking coin purchases and XP deductions."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hint_usages"
    )
    level = models.ForeignKey(
        Level,
        on_delete=models.CASCADE,
        related_name="hint_usages"
    )
    hint = models.ForeignKey(
        LevelHint,
        on_delete=models.CASCADE,
        related_name="usages"
    )
    tier_revealed = models.SmallIntegerField()
    coins_spent = models.SmallIntegerField(default=0)
    xp_penalized = models.SmallIntegerField(default=0)
    revealed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "progress_hintusage"
        unique_together = [("user", "level", "hint")]
        ordering = ["-revealed_at"]

    def __str__(self) -> str:
        return f"{self.user.username} unlocked hint {self.tier_revealed} for level {self.level.id}"


class LevelCompletion(models.Model):
    """Represents completion statistics per-user, per-level."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="completions"
    )
    level = models.ForeignKey(
        Level,
        on_delete=models.CASCADE,
        related_name="completions"
    )
    is_completed = models.BooleanField(default=False)
    first_completed_at = models.DateTimeField(null=True, blank=True)
    best_solve_time_seconds = models.IntegerField(null=True, blank=True)
    completed_without_hints = models.BooleanField(default=True)
    xp_earned = models.SmallIntegerField(default=0)
    coins_earned = models.SmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "progress_levelcompletion"
        unique_together = [("user", "level")]

    def __str__(self) -> str:
        return f"{self.user.username} completed Level {self.level.id}"

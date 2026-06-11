import uuid
from django.db import models
from django.conf import settings
from apps.levels.models import Level


class ChallengeType(models.TextChoices):
    """Enumeration of available challenge types for daily objectives."""
    COMPLETE_LEVEL = "complete_level", "Complete a Level"
    COMPLETE_BOSS_LEVEL = "complete_boss_level", "Complete a Boss Level"
    USE_NO_HINTS = "use_no_hints", "Use No Hints"
    COMPLETE_FIRST_TRY = "complete_first_try", "Complete a Level First Try"
    EARN_XP_TARGET = "earn_xp_target", "Earn XP Target"
    EARN_COIN_TARGET = "earn_coin_target", "Earn Coin Target"


class DailyChallenge(models.Model):
    """Daily challenge metadata specifying the objective and rewards for a particular date."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField(unique=True, db_index=True)
    challenge_type = models.CharField(
        max_length=30,
        choices=ChallengeType.choices
    )
    target_level = models.ForeignKey(
        Level,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="daily_challenges"
    )
    target_value = models.IntegerField(default=1)
    xp_reward = models.SmallIntegerField(default=50)
    coin_reward = models.SmallIntegerField(default=20)
    title = models.CharField(max_length=200)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "challenges_dailychallenge"
        ordering = ["-date"]

    def __str__(self) -> str:
        return f"{self.date}: {self.title} ({self.challenge_type})"


class UserChallengeProgress(models.Model):
    """Tracks a specific user's progress toward completing a daily challenge."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="challenge_progresses"
    )
    daily_challenge = models.ForeignKey(
        DailyChallenge,
        on_delete=models.CASCADE,
        related_name="user_progresses"
    )
    current_value = models.IntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "challenges_userchallengeprogress"
        unique_together = [("user", "daily_challenge")]

    def __str__(self) -> str:
        status = "Completed" if self.is_completed else f"Progress: {self.current_value}/{self.daily_challenge.target_value}"
        return f"{self.user.username} - {self.daily_challenge.title} ({status})"


class ChallengeCompletion(models.Model):
    """Historical ledger of completed daily challenges and awarded items."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="challenge_completions"
    )
    daily_challenge = models.ForeignKey(
        DailyChallenge,
        on_delete=models.RESTRICT,
        related_name="completions"
    )
    completed_at = models.DateTimeField(auto_now_add=True)
    streak_count = models.IntegerField(default=1)
    xp_awarded = models.SmallIntegerField(default=0)
    coin_awarded = models.SmallIntegerField(default=0)

    class Meta:
        db_table = "challenges_challengecompletion"
        unique_together = [("user", "daily_challenge")]
        ordering = ["-completed_at"]

    def __str__(self) -> str:
        return f"{self.user.username} completed {self.daily_challenge.title} on {self.completed_at.date()}"

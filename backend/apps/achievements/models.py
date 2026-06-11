import uuid
from django.db import models
from django.conf import settings
from apps.levels.models import Arc


class AchievementCategory(models.TextChoices):
    PROGRESS = "progress", "Progress"
    STREAK = "streak", "Streak"
    SOCIAL = "social", "Social"
    SPECIAL = "special", "Special"
    SECRET = "secret", "Secret"


class TriggerType(models.TextChoices):
    LEVEL_COMPLETE_COUNT = "level_complete_count", "Level Complete Count"
    STREAK_DAYS = "streak_days", "Streak Days"
    XP_MILESTONE = "xp_milestone", "XP Milestone"
    PERFECT_SCORE = "perfect_score", "Perfect Score"
    FIRST_TRY = "first_try", "First Try"
    BOSS_DEFEAT = "boss_defeat", "Boss Defeat"
    ARC_COMPLETE = "arc_complete", "Arc Complete"


class BadgeTier(models.TextChoices):
    BRONZE = "bronze", "Bronze"
    SILVER = "silver", "Silver"
    GOLD = "gold", "Gold"
    PLATINUM = "platinum", "Platinum"
    LEGENDARY = "legendary", "Legendary"


class Achievement(models.Model):
    """Achievement definitions catalog containing trigger limits and xp/coin rewards."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField()
    icon_name = models.CharField(max_length=100)
    badge_color_hex = models.CharField(max_length=7, default="#FFD700")
    category = models.CharField(
        max_length=30,
        choices=AchievementCategory.choices,
        default=AchievementCategory.PROGRESS
    )
    trigger_type = models.CharField(
        max_length=50,
        choices=TriggerType.choices
    )
    trigger_threshold = models.IntegerField(null=True, blank=True)
    trigger_metadata = models.JSONField(null=True, blank=True)
    xp_reward = models.SmallIntegerField(default=0)
    coin_reward = models.SmallIntegerField(default=0)
    is_secret = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    display_order = models.SmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "achievements_achievement"
        ordering = ["display_order", "name"]

    def __str__(self) -> str:
        return self.name


class UserAchievement(models.Model):
    """Junction table logging user achievements unlocked."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="achievements"
    )
    achievement = models.ForeignKey(
        Achievement,
        on_delete=models.RESTRICT,
        related_name="user_achievements"
    )
    earned_at = models.DateTimeField(auto_now_add=True)
    trigger_context = models.JSONField(null=True, blank=True)
    xp_awarded = models.SmallIntegerField(default=0)
    coin_awarded = models.SmallIntegerField(default=0)
    notification_sent = models.BooleanField(default=False)

    class Meta:
        db_table = "achievements_userachievement"
        unique_together = [("user", "achievement")]

    def __str__(self) -> str:
        return f"{self.user.username} unlocked {self.achievement.name}"


class Badge(models.Model):
    """Definitions catalog for showcase badges earned upon milestones or arc completions."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField()
    icon_name = models.CharField(max_length=100)
    tier = models.CharField(
        max_length=20,
        choices=BadgeTier.choices,
        default=BadgeTier.BRONZE
    )
    category = models.CharField(max_length=30)
    is_arc_badge = models.BooleanField(default=False)
    arc = models.ForeignKey(
        Arc,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="badge"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "achievements_badge"

    def __str__(self) -> str:
        return self.name


class UserBadge(models.Model):
    """Junction table mapping badges earned by users, supporting showcase displays on profiles."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="badges"
    )
    badge = models.ForeignKey(
        Badge,
        on_delete=models.RESTRICT,
        related_name="user_badges"
    )
    is_displayed = models.BooleanField(default=True)
    display_slot = models.SmallIntegerField(null=True, blank=True)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "achievements_userbadge"
        unique_together = [("user", "badge")]

    def __str__(self) -> str:
        return f"{self.user.username} earned badge {self.badge.name}"


class AchievementProgress(models.Model):
    """Junction tracking user progression parameters (current values vs threshold values)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="achievements_progress"
    )
    achievement = models.ForeignKey(
        Achievement,
        on_delete=models.CASCADE,
        related_name="progress_logs"
    )
    current_value = models.IntegerField(default=0)
    target_value = models.IntegerField()
    is_unlocked = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "achievements_progress"
        unique_together = [("user", "achievement")]

    def __str__(self) -> str:
        return f"{self.user.username} - {self.achievement.name} Progress ({self.current_value}/{self.target_value})"

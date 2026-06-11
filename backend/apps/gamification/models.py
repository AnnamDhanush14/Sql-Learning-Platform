import uuid
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError


class XPTransactionType(models.TextChoices):
    LEVEL_COMPLETE = "level_complete", "Level Complete"
    FIRST_TRY_BONUS = "first_try_bonus", "First Try Bonus"
    SPEED_BONUS = "speed_bonus", "Speed Bonus"
    HINT_PENALTY = "hint_penalty", "Hint Penalty"
    STREAK_BONUS = "streak_bonus", "Streak Bonus"
    DAILY_CHALLENGE = "daily_challenge", "Daily Challenge"
    ADMIN_GRANT = "admin_grant", "Admin Grant"
    ADMIN_DEDUCT = "admin_deduct", "Admin Deduction"


class CoinTransactionType(models.TextChoices):
    LEVEL_COMPLETE = "level_complete", "Level Complete"
    STREAK_BONUS = "streak_bonus", "Streak Bonus"
    SPEND_HINT = "spend_hint", "Spend Hint"
    SPEND_FREEZE = "spend_freeze", "Spend Streak Freeze"
    ADMIN_GRANT = "admin_grant", "Admin Grant"
    ADMIN_DEDUCT = "admin_deduct", "Admin Deduction"


class RewardType(models.TextChoices):
    STREAK_FREEZE = "streak_freeze", "Streak Freeze Token"
    COSMETICS_THEME = "cosmetics_theme", "Cosmetic UI Theme"
    CUSTOM_TITLE = "custom_title", "Custom User Profile Title"


class XPTransaction(models.Model):
    """Append-only transaction log tracking user XP changes.
    Updates or deletes are blocked by model-level validation.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="xp_transactions"
    )
    amount = models.IntegerField()
    transaction_type = models.CharField(
        max_length=30,
        choices=XPTransactionType.choices
    )
    reference_id = models.UUIDField(null=True, blank=True)
    balance_after = models.IntegerField()
    description = models.CharField(max_length=200, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "gamification_xptransaction"
        ordering = ["-created_at"]

    def clean(self) -> None:
        if self.pk:
            raise ValidationError("XP transactions are immutable and cannot be updated.")

    def delete(self, *args, **kwargs) -> None:
        raise ValidationError("XP transactions are immutable and cannot be deleted.")

    def save(self, *args, **kwargs) -> None:
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.user.username} XP transaction ({self.amount})"


class CoinTransaction(models.Model):
    """Append-only transaction log tracking user coin balance changes.
    Updates or deletes are blocked by model-level validation.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="coin_transactions"
    )
    amount = models.IntegerField()
    transaction_type = models.CharField(
        max_length=30,
        choices=CoinTransactionType.choices
    )
    reference_id = models.UUIDField(null=True, blank=True)
    balance_after = models.IntegerField()
    description = models.CharField(max_length=200, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "gamification_cointransaction"
        ordering = ["-created_at"]

    def clean(self) -> None:
        if self.pk:
            raise ValidationError("Coin transactions are immutable and cannot be updated.")

    def delete(self, *args, **kwargs) -> None:
        raise ValidationError("Coin transactions are immutable and cannot be deleted.")

    def save(self, *args, **kwargs) -> None:
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.user.username} Coin transaction ({self.amount})"


class UserWallet(models.Model):
    """Cached representation of user XP and Coin balances.
    All balances must be derived/synchronized from XPTransaction and CoinTransaction logs.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wallet"
    )
    xp_balance = models.IntegerField(default=0)
    coin_balance = models.IntegerField(default=0)
    platform_level = models.IntegerField(default=1)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "gamification_userwallet"

    def __str__(self) -> str:
        return f"{self.user.username}'s Wallet (XP: {self.xp_balance}, Coins: {self.coin_balance})"


class UserStreak(models.Model):
    """Keeps track of daily streaks, freeze usages, and qualifying activity logs."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="streak"
    )
    current_streak = models.SmallIntegerField(default=0)
    longest_streak = models.SmallIntegerField(default=0)
    last_activity_date = models.DateField(null=True, blank=True)
    streak_start_date = models.DateField(null=True, blank=True)
    freeze_count = models.SmallIntegerField(default=0)
    freeze_used_today = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "gamification_userstreak"

    def __str__(self) -> str:
        return f"{self.user.username} Streak: {self.current_streak} days"


class RewardClaim(models.Model):
    """Logs purchases or claims of titles, UI themes, and freeze tokens."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="claims"
    )
    reward_type = models.CharField(
        max_length=30,
        choices=RewardType.choices
    )
    coin_cost = models.IntegerField(default=0)
    claim_metadata = models.JSONField(null=True, blank=True)
    claimed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "gamification_rewardclaim"

    def __str__(self) -> str:
        return f"{self.user.username} claimed {self.reward_type} ({self.coin_cost} coins)"

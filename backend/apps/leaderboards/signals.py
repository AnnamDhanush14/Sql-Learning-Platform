from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from apps.gamification.models import XPTransaction, UserStreak
from apps.progress.models import LevelCompletion
from apps.achievements.models import UserAchievement
from apps.leaderboards.models import LeaderboardType
from apps.leaderboards.services import LeaderboardService


@receiver(post_save, sender=XPTransaction)
def on_xp_transaction(sender, instance, created: bool, **kwargs) -> None:
    """Updates global, weekly, and monthly XP rankings when a new transaction is logged."""
    if not created:
        return

    user_id = str(instance.user.id)
    today = timezone.localdate()

    # 1. Update Global XP (using absolute new total balance_after)
    LeaderboardService.update_user_score(
        user_id=user_id,
        leaderboard_type=LeaderboardType.GLOBAL_XP,
        score=instance.balance_after,
        date_obj=today
    )

    # 2. Increment Weekly and Monthly XP
    if instance.amount != 0:
        LeaderboardService.increment_user_score(
            user_id=user_id,
            leaderboard_type=LeaderboardType.WEEKLY_XP,
            amount=instance.amount,
            date_obj=today
        )
        LeaderboardService.increment_user_score(
            user_id=user_id,
            leaderboard_type=LeaderboardType.MONTHLY_XP,
            amount=instance.amount,
            date_obj=today
        )


@receiver(post_save, sender=LevelCompletion)
def on_level_completion(sender, instance, created: bool, **kwargs) -> None:
    """Updates level rank scores in Redis when a user completes a level."""
    if not instance.is_completed:
        return

    user = instance.user
    today = timezone.localdate()

    # Count all completed levels
    score = LevelCompletion.objects.filter(user=user, is_completed=True).count()

    LeaderboardService.update_user_score(
        user_id=str(user.id),
        leaderboard_type=LeaderboardType.LEVEL,
        score=score,
        date_obj=today
    )


@receiver(post_save, sender=UserAchievement)
def on_user_achievement(sender, instance, created: bool, **kwargs) -> None:
    """Updates achievement counts leaderboard when a user unlocks a new badge."""
    if not created:
        return

    user = instance.user
    today = timezone.localdate()

    # Count achievements
    score = UserAchievement.objects.filter(user=user).count()

    LeaderboardService.update_user_score(
        user_id=str(user.id),
        leaderboard_type=LeaderboardType.ACHIEVEMENT,
        score=score,
        date_obj=today
    )


@receiver(post_save, sender=UserStreak)
def on_user_streak(sender, instance, created: bool, **kwargs) -> None:
    """Updates user streak rankings score in Redis upon streak updates."""
    user_id = str(instance.user.id)
    today = timezone.localdate()

    LeaderboardService.update_user_score(
        user_id=user_id,
        leaderboard_type=LeaderboardType.STREAK,
        score=instance.current_streak,
        date_obj=today
    )

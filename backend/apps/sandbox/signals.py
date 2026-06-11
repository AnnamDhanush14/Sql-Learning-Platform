import logging
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.gamification.models import XPTransaction, UserStreak
from apps.progress.models import LevelCompletion
from apps.achievements.models import UserAchievement
from apps.sandbox.models import QuerySubmission

logger = logging.getLogger(__name__)


@receiver(post_save, sender=XPTransaction)
def on_xp_transaction(sender, instance, created: bool, **kwargs) -> None:
    """Listens to XPTransaction events to update sandbox statistics or audit logs."""
    if created:
        logger.info(f"Sandbox signal logged XP transaction for user {instance.user.id}: {instance.amount} XP")


@receiver(post_save, sender=LevelCompletion)
def on_level_completion(sender, instance, created: bool, **kwargs) -> None:
    """Listens to LevelCompletion events, e.g., to archive associated sandbox playground sessions."""
    if created and instance.is_completed:
        logger.info(f"Sandbox signal logged level completion for user {instance.user.id} on level {instance.level.id}")


@receiver(post_save, sender=UserAchievement)
def on_user_achievement(sender, instance, created: bool, **kwargs) -> None:
    """Listens to UserAchievement events to track achievement-based unlock statuses in the sandbox."""
    if created:
        logger.info(f"Sandbox signal logged achievement unlocked for user {instance.user.id}: {instance.achievement.name}")


@receiver(post_save, sender=UserStreak)
def on_user_streak(sender, instance, created: bool, **kwargs) -> None:
    """Listens to UserStreak updates to monitor streak eligibility rules in sandbox playground sessions."""
    logger.info(f"Sandbox signal logged streak update for user {instance.user.id}: {instance.current_streak} days")

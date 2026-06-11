from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings

from apps.progress.models import LevelCompletion
from apps.gamification.models import UserStreak, UserWallet
from apps.achievements.services import AchievementService
from apps.achievements.models import TriggerType


@receiver(post_save, sender=LevelCompletion)
def on_level_completion(sender, instance, created: bool, **kwargs) -> None:
    """Listens to LevelCompletion saves to trigger completion count, boss, and hint-free achievements."""
    if instance.is_completed:
        user = instance.user
        
        # 1. Total level completions check
        total_completed = LevelCompletion.objects.filter(user=user, is_completed=True).count()
        AchievementService.evaluate_achievements(
            user=user,
            trigger_type=TriggerType.LEVEL_COMPLETE_COUNT,
            value=total_completed,
            reference_id=instance.level.id
        )

        # 2. Boss defeat check
        if instance.level.is_boss_level:
            AchievementService.evaluate_achievements(
                user=user,
                trigger_type=TriggerType.BOSS_DEFEAT,
                value=1,
                reference_id=instance.level.id
            )

        # 3. Hint-free victory check
        if instance.completed_without_hints:
            AchievementService.evaluate_achievements(
                user=user,
                trigger_type=TriggerType.PERFECT_SCORE,
                value=1,
                reference_id=instance.level.id
            )

        # 4. Arc complete check
        # Verify if all levels in the arc are completed
        arc = instance.level.arc
        total_levels_in_arc = arc.levels.count()
        completed_in_arc = LevelCompletion.objects.filter(
            user=user,
            level__arc=arc,
            is_completed=True
        ).count()

        if total_levels_in_arc > 0 and completed_in_arc == total_levels_in_arc:
            AchievementService.evaluate_achievements(
                user=user,
                trigger_type=TriggerType.ARC_COMPLETE,
                value=arc.id,
                reference_id=arc.id
            )


@receiver(post_save, sender=UserStreak)
def on_streak_update(sender, instance, created: bool, **kwargs) -> None:
    """Listens to UserStreak updates to trigger daily streak milestone achievements."""
    if not created:
        AchievementService.evaluate_achievements(
            user=instance.user,
            trigger_type=TriggerType.STREAK_DAYS,
            value=instance.current_streak
        )


@receiver(post_save, sender=UserWallet)
def on_wallet_update(sender, instance, created: bool, **kwargs) -> None:
    """Listens to UserWallet balance saves to trigger XP milestones."""
    if not created:
        AchievementService.evaluate_achievements(
            user=instance.user,
            trigger_type=TriggerType.XP_MILESTONE,
            value=instance.xp_balance
        )

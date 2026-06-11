from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

from apps.progress.models import LevelCompletion
from apps.achievements.models import UserAchievement, UserBadge
from apps.challenges.models import DailyChallenge, ChallengeCompletion
from apps.gamification.models import XPTransaction, CoinTransaction, UserStreak
from apps.ai_tutor.models import LearningRecommendation
from apps.notifications.services import NotificationService
from apps.notifications.models import NotificationType

User = get_user_model()


@receiver(post_save, sender=LevelCompletion)
def on_level_completion(sender, instance, created: bool, **kwargs) -> None:
    """Generates a LEVEL_COMPLETED notification upon level completes."""
    if instance.is_completed:
        NotificationService.create_notification(
            user=instance.user,
            notification_type=NotificationType.LEVEL_COMPLETED,
            title="Level Completed!",
            message=f"Great job! You completed Level {instance.level.id}: {instance.level.title}.",
            payload={
                "level_id": instance.level.id,
                "level_title": instance.level.title,
                "xp_earned": instance.xp_earned,
                "coins_earned": instance.coins_earned
            }
        )


@receiver(post_save, sender=UserAchievement)
def on_achievement_unlocked(sender, instance, created: bool, **kwargs) -> None:
    """Generates an ACHIEVEMENT_UNLOCKED notification when an achievement is unlocked."""
    if created:
        NotificationService.create_notification(
            user=instance.user,
            notification_type=NotificationType.ACHIEVEMENT_UNLOCKED,
            title="Achievement Unlocked!",
            message=f"Congratulations! You unlocked the achievement: {instance.achievement.name}.",
            payload={
                "achievement_id": str(instance.achievement.id),
                "achievement_name": instance.achievement.name,
                "xp_awarded": instance.xp_awarded,
                "coin_awarded": instance.coin_awarded
            }
        )


@receiver(post_save, sender=UserBadge)
def on_badge_earned(sender, instance, created: bool, **kwargs) -> None:
    """Generates a BADGE_EARNED notification when a user earns a badge."""
    if created:
        NotificationService.create_notification(
            user=instance.user,
            notification_type=NotificationType.BADGE_EARNED,
            title="Badge Earned!",
            message=f"Incredible! You earned the {instance.badge.tier.title()} Badge: {instance.badge.name}.",
            payload={
                "badge_id": str(instance.badge.id),
                "badge_name": instance.badge.name,
                "tier": instance.badge.tier
            }
        )


@receiver(post_save, sender=DailyChallenge)
def on_daily_challenge_created(sender, instance, created: bool, **kwargs) -> None:
    """Listens to new DailyChallenges and generates ready notifications for active users."""
    if created:
        # Notify all active users that the daily challenge is ready
        active_users = User.objects.filter(is_active=True)
        for user in active_users:
            NotificationService.create_notification(
                user=user,
                notification_type=NotificationType.DAILY_CHALLENGE_READY,
                title="Daily Challenge Ready!",
                message=f"Today's challenge is ready: '{instance.title}'. Complete it to earn rewards!",
                payload={
                    "challenge_id": str(instance.id),
                    "challenge_date": str(instance.date),
                    "title": instance.title
                }
            )


@receiver(post_save, sender=ChallengeCompletion)
def on_challenge_completed(sender, instance, created: bool, **kwargs) -> None:
    """Generates a DAILY_CHALLENGE_COMPLETED notification upon daily challenge completion."""
    if created:
        NotificationService.create_notification(
            user=instance.user,
            notification_type=NotificationType.DAILY_CHALLENGE_COMPLETED,
            title="Challenge Completed!",
            message=f"Awesome! You completed today's daily challenge: {instance.daily_challenge.title}.",
            payload={
                "challenge_id": str(instance.daily_challenge.id),
                "challenge_title": instance.daily_challenge.title,
                "streak_count": instance.streak_count,
                "xp_awarded": instance.xp_awarded,
                "coin_awarded": instance.coin_awarded
            }
        )


@receiver(post_save, sender=UserStreak)
def on_streak_updated(sender, instance, created: bool, **kwargs) -> None:
    """Generates a STREAK_MILESTONE notification when user current_streak is updated to milestones."""
    if not created:
        # Check if the streak just incremented (we check this conceptually, e.g. multiple of 7 or positive)
        # Streaks milestones triggered for positive counts
        if instance.current_streak > 0:
            # Generate milestone notifications for every 7 days, or first day, or 3 days
            is_milestone = instance.current_streak in [1, 3, 7, 14, 30, 50, 100] or (instance.current_streak % 7 == 0)
            if is_milestone:
                NotificationService.create_notification(
                    user=instance.user,
                    notification_type=NotificationType.STREAK_MILESTONE,
                    title="Streak Milestone!",
                    message=f"Wow! You are on a {instance.current_streak}-day SQL solving streak! Keep it up!",
                    payload={
                        "streak_count": instance.current_streak,
                        "longest_streak": instance.longest_streak
                    }
                )


@receiver(post_save, sender=XPTransaction)
def on_xp_earned(sender, instance, created: bool, **kwargs) -> None:
    """Generates an XP_REWARD notification when a user earns XP."""
    if created and instance.amount > 0:
        NotificationService.create_notification(
            user=instance.user,
            notification_type=NotificationType.XP_REWARD,
            title="XP Earned!",
            message=f"You earned +{instance.amount} XP for {instance.transaction_type.replace('_', ' ').title()}.",
            payload={
                "amount": instance.amount,
                "transaction_type": instance.transaction_type,
                "balance_after": instance.balance_after
            }
        )


@receiver(post_save, sender=CoinTransaction)
def on_coin_earned(sender, instance, created: bool, **kwargs) -> None:
    """Generates a COIN_REWARD notification when a user earns coins."""
    if created and instance.amount > 0:
        NotificationService.create_notification(
            user=instance.user,
            notification_type=NotificationType.COIN_REWARD,
            title="Coins Earned!",
            message=f"You earned +{instance.amount} coins for {instance.transaction_type.replace('_', ' ').title()}.",
            payload={
                "amount": instance.amount,
                "transaction_type": instance.transaction_type,
                "balance_after": instance.balance_after
            }
        )


@receiver(post_save, sender=LearningRecommendation)
def on_learning_recommendation(sender, instance, created: bool, **kwargs) -> None:
    """Generates an AI_TUTOR_RECOMMENDATION notification when a new recommendation is suggested."""
    if created:
        NotificationService.create_notification(
            user=instance.user,
            notification_type=NotificationType.AI_TUTOR_RECOMMENDATION,
            title="AI Tutor Recommendation",
            message=f"A new Socratic learning recommendation is ready: reinforce '{instance.concept_name}'.",
            payload={
                "recommendation_id": str(instance.id),
                "concept_name": instance.concept_name,
                "difficulty": instance.difficulty
            }
        )

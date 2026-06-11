from typing import List, Optional, Any
from django.db import transaction
from django.db.models import F

from apps.achievements.models import (
    Achievement,
    UserAchievement,
    Badge,
    UserBadge,
    AchievementProgress,
    TriggerType
)
from apps.gamification.services import GamificationService
from apps.gamification.models import XPTransactionType, CoinTransactionType

# Typings import helper
from django.contrib.auth import get_user_model
User = get_user_model()


class AchievementService:
    """Service layer coordinating event-driven achievement checks, unlocks, and badge awards."""

    @classmethod
    @transaction.atomic
    def evaluate_achievements(
        cls, user: User, trigger_type: str, value: int, reference_id: Optional[Any] = None
    ) -> List[UserAchievement]:
        """Evaluates active achievements matching the trigger event type, updating progress and unlocking rewards."""
        unlocked_achievements = []
        
        # Fetch active achievements for this event trigger type
        achievements = Achievement.objects.filter(trigger_type=trigger_type, is_active=True)
        if not achievements.exists():
            return unlocked_achievements

        for achievement in achievements:
            # Skip if already unlocked
            if UserAchievement.objects.filter(user=user, achievement=achievement).exists():
                continue

            target = achievement.trigger_threshold or 1

            # Fetch or create progress record
            progress, _ = AchievementProgress.objects.select_for_update().get_or_create(
                user=user,
                achievement=achievement,
                defaults={"target_value": target}
            )

            # Set current progression to the highest achieved value
            if value > progress.current_value:
                progress.current_value = value
                
            # If target threshold met, unlock achievement
            if progress.current_value >= progress.target_value and not progress.is_unlocked:
                progress.is_unlocked = True
                progress.save()

                # Instantiate UserAchievement
                ua = UserAchievement.objects.create(
                    user=user,
                    achievement=achievement,
                    xp_awarded=achievement.xp_reward,
                    coin_awarded=achievement.coin_reward,
                    trigger_context={"event_value": value, "reference_id": str(reference_id)}
                )

                # Award Gamification XP and Coin transactions
                if achievement.xp_reward > 0:
                    GamificationService.award_xp(
                        user=user,
                        amount=achievement.xp_reward,
                        transaction_type=XPTransactionType.ACHIEVEMENT,
                        description=f"Unlocked Achievement: {achievement.name}"
                    )
                
                if achievement.coin_reward > 0:
                    GamificationService.award_coins(
                        user=user,
                        amount=achievement.coin_reward,
                        transaction_type=CoinTransactionType.ADMIN_GRANT,
                        description=f"Unlocked Achievement: {achievement.name}"
                    )

                # Check if there is a matching Badge definition for this achievement
                # Standard convention: Badge slug matches Achievement slug
                badge = Badge.objects.filter(slug=achievement.slug, is_active=True).first()
                if badge:
                    cls.grant_badge(user, badge)

                unlocked_achievements.append(ua)
            else:
                progress.save()

        return unlocked_achievements

    @classmethod
    @transaction.atomic
    def grant_badge(cls, user: User, badge: Badge) -> UserBadge:
        """Atomically grants a showcase badge to the user's collection."""
        ub, _ = UserBadge.objects.get_or_create(
            user=user,
            badge=badge,
            defaults={"is_displayed": True}
        )
        return ub

    @classmethod
    def get_user_achievements(cls, user: User) -> List[UserAchievement]:
        """Retrieves list of user unlocked achievements, prefetching catalogs."""
        return list(
            UserAchievement.objects.filter(user=user)
            .select_related("achievement")
            .order_by("-earned_at")
        )

    @classmethod
    def get_achievement_progress(cls, user: User) -> List[AchievementProgress]:
        """Retrieves user current achievements progression logs."""
        return list(
            AchievementProgress.objects.filter(user=user)
            .select_related("achievement")
            .order_by("achievement__display_order")
        )

    @classmethod
    def get_badge_collection(cls, user: User) -> List[UserBadge]:
        """Retrieves user earned badges catalog."""
        return list(
            UserBadge.objects.filter(user=user)
            .select_related("badge")
            .order_by("-earned_at")
        )

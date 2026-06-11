import random
from datetime import date, timedelta
from typing import Optional
from django.db import transaction
from django.utils import timezone
from django.contrib.auth import get_user_model

from apps.levels.models import Level
from apps.challenges.models import DailyChallenge, UserChallengeProgress, ChallengeCompletion, ChallengeType

User = get_user_model()


class ChallengeService:
    """Coordinates daily challenge generation, rotation, tracking, and rewards payouts."""

    @classmethod
    def _calculate_next_streak(cls, user: User, challenge_date: date) -> int:
        """Calculates the consecutive completion streak based on the previous day's status."""
        yesterday = challenge_date - timedelta(days=1)
        yesterday_completion = ChallengeCompletion.objects.filter(
            user=user,
            daily_challenge__date=yesterday
        ).first()
        if yesterday_completion:
            return yesterday_completion.streak_count + 1
        return 1

    @classmethod
    @transaction.atomic
    def get_or_create_daily_challenge(cls, challenge_date: date) -> DailyChallenge:
        """Atomically retrieves today's challenge or generates a new randomized challenge."""
        challenge = DailyChallenge.objects.filter(date=challenge_date).first()
        if challenge:
            return challenge

        # Define candidate types
        types = list(ChallengeType)
        selected_type = random.choice(types)

        # Get eligible published levels
        published_levels = Level.objects.filter(is_published=True, is_daily_challenge_eligible=True)
        
        target_level = None
        target_value = 1
        xp_reward = 50
        coin_reward = 20

        if selected_type == ChallengeType.COMPLETE_BOSS_LEVEL:
            boss_levels = list(published_levels.filter(is_boss_level=True))
            if boss_levels:
                target_level = random.choice(boss_levels)
            else:
                # Fallback to any level completion if no boss levels are published
                selected_type = ChallengeType.COMPLETE_LEVEL
                if published_levels.exists():
                    target_level = random.choice(list(published_levels))

        elif selected_type in [ChallengeType.COMPLETE_LEVEL, ChallengeType.USE_NO_HINTS, ChallengeType.COMPLETE_FIRST_TRY]:
            if published_levels.exists():
                target_level = random.choice(list(published_levels))

        elif selected_type == ChallengeType.EARN_XP_TARGET:
            target_value = random.choice([50, 75, 100, 125, 150])
            xp_reward = 60
            coin_reward = 25

        elif selected_type == ChallengeType.EARN_COIN_TARGET:
            target_value = random.choice([10, 15, 20, 25, 30])
            xp_reward = 40
            coin_reward = 30

        # Construct title and description dynamically
        title = ""
        description = ""

        if selected_type == ChallengeType.COMPLETE_LEVEL:
            if target_level:
                title = f"Conquer Level {target_level.id}"
                description = f"Complete the level '{target_level.title}' today."
            else:
                title = "Solve a Challenge"
                description = "Complete any level today."

        elif selected_type == ChallengeType.COMPLETE_BOSS_LEVEL:
            if target_level:
                title = f"Defeat Boss {target_level.id}"
                description = f"Complete the boss level '{target_level.title}' today."
            else:
                title = "Boss Rush"
                description = "Complete any boss level today."

        elif selected_type == ChallengeType.USE_NO_HINTS:
            if target_level:
                title = f"Mastermind Level {target_level.id}"
                description = f"Complete level '{target_level.title}' without using hints."
            else:
                title = "Perfect Thinker"
                description = "Complete any level without using any hints."

        elif selected_type == ChallengeType.COMPLETE_FIRST_TRY:
            if target_level:
                title = f"Flawless Level {target_level.id}"
                description = f"Complete level '{target_level.title}' on your first attempt."
            else:
                title = "Perfect First Run"
                description = "Complete any level on your first try."

        elif selected_type == ChallengeType.EARN_XP_TARGET:
            title = "XP Milestone"
            description = f"Earn a total of {target_value} XP today."

        elif selected_type == ChallengeType.EARN_COIN_TARGET:
            title = "Gold Rush"
            description = f"Earn a total of {target_value} coins today."

        # Create challenge object handling concurrent transactions gracefully
        challenge, created = DailyChallenge.objects.get_or_create(
            date=challenge_date,
            defaults={
                "challenge_type": selected_type,
                "target_level": target_level,
                "target_value": target_value,
                "xp_reward": xp_reward,
                "coin_reward": coin_reward,
                "title": title,
                "description": description
            }
        )
        return challenge

    @classmethod
    def get_challenge_progress(cls, user: User, challenge_date: date) -> UserChallengeProgress:
        """Retrieves user progress for the challenge of the specified date, creating progress if missing."""
        challenge = cls.get_or_create_daily_challenge(challenge_date)
        progress, _ = UserChallengeProgress.objects.get_or_create(
            user=user,
            daily_challenge=challenge,
            defaults={"current_value": 0}
        )
        return progress

    @classmethod
    @transaction.atomic
    def update_challenge_progress(cls, user: User, challenge: DailyChallenge, increment_value: int) -> UserChallengeProgress:
        """Atomically increments challenge progress and issues rewards if the target threshold is met."""
        progress, created = UserChallengeProgress.objects.get_or_create(
            user=user,
            daily_challenge=challenge,
            defaults={"current_value": 0}
        )

        if progress.is_completed:
            return progress

        progress = UserChallengeProgress.objects.select_for_update().get(id=progress.id)
        progress.current_value += increment_value

        if progress.current_value >= challenge.target_value:
            progress.is_completed = True
            progress.completed_at = timezone.now()
            progress.save()

            # Award rewards
            from apps.gamification.services import GamificationService
            from apps.gamification.models import XPTransactionType, CoinTransactionType

            streak = cls._calculate_next_streak(user, challenge.date)

            completion, comp_created = ChallengeCompletion.objects.get_or_create(
                user=user,
                daily_challenge=challenge,
                defaults={
                    "streak_count": streak,
                    "xp_awarded": challenge.xp_reward,
                    "coin_awarded": challenge.coin_reward
                }
            )

            if comp_created:
                GamificationService.award_xp(
                    user=user,
                    amount=challenge.xp_reward,
                    transaction_type=XPTransactionType.DAILY_CHALLENGE,
                    reference_id=completion.id,
                    description=f"Completed Daily Challenge: {challenge.title}"
                )
                GamificationService.award_coins(
                    user=user,
                    amount=challenge.coin_reward,
                    transaction_type=CoinTransactionType.LEVEL_COMPLETE,
                    reference_id=completion.id,
                    description=f"Completed Daily Challenge: {challenge.title}"
                )
        else:
            progress.save()

        return progress

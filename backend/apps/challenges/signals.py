from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from apps.progress.models import LevelCompletion, LevelAttempt
from apps.gamification.models import XPTransaction, CoinTransaction, XPTransactionType
from apps.challenges.models import ChallengeType
from apps.challenges.services import ChallengeService


@receiver(post_save, sender=LevelCompletion)
def on_level_completion(sender, instance, created: bool, **kwargs) -> None:
    """Updates challenge progress when a user completes a level, assessing task requirements."""
    if not instance.is_completed:
        return

    user = instance.user
    today = timezone.localdate()
    challenge = ChallengeService.get_or_create_daily_challenge(today)

    if challenge.challenge_type == ChallengeType.COMPLETE_LEVEL:
        if challenge.target_level is None or challenge.target_level == instance.level:
            ChallengeService.update_challenge_progress(user, challenge, 1)

    elif challenge.challenge_type == ChallengeType.COMPLETE_BOSS_LEVEL:
        if instance.level.is_boss_level:
            if challenge.target_level is None or challenge.target_level == instance.level:
                ChallengeService.update_challenge_progress(user, challenge, 1)

    elif challenge.challenge_type == ChallengeType.USE_NO_HINTS:
        if instance.completed_without_hints:
            if challenge.target_level is None or challenge.target_level == instance.level:
                ChallengeService.update_challenge_progress(user, challenge, 1)

    elif challenge.challenge_type == ChallengeType.COMPLETE_FIRST_TRY:
        # Check total attempts to ensure it was solved on first attempt
        attempts_count = LevelAttempt.objects.filter(user=user, level=instance.level).count()
        if attempts_count == 1:
            if challenge.target_level is None or challenge.target_level == instance.level:
                ChallengeService.update_challenge_progress(user, challenge, 1)


@receiver(post_save, sender=XPTransaction)
def on_xp_transaction(sender, instance, created: bool, **kwargs) -> None:
    """Updates XP milestone challenge progress upon positive non-challenge transaction events."""
    if not created or instance.amount <= 0:
        return

    # Skip daily challenge rewards to avoid feedback loop
    if instance.transaction_type == XPTransactionType.DAILY_CHALLENGE:
        return

    user = instance.user
    today = timezone.localdate()
    challenge = ChallengeService.get_or_create_daily_challenge(today)

    if challenge.challenge_type == ChallengeType.EARN_XP_TARGET:
        ChallengeService.update_challenge_progress(user, challenge, instance.amount)


@receiver(post_save, sender=CoinTransaction)
def on_coin_transaction(sender, instance, created: bool, **kwargs) -> None:
    """Updates coin milestone challenge progress upon positive non-challenge transaction events."""
    if not created or instance.amount <= 0:
        return

    # Skip daily challenge rewards (which use description prefix) to avoid feedback loop
    if instance.description and instance.description.startswith("Completed Daily Challenge:"):
        return

    user = instance.user
    today = timezone.localdate()
    challenge = ChallengeService.get_or_create_daily_challenge(today)

    if challenge.challenge_type == ChallengeType.EARN_COIN_TARGET:
        ChallengeService.update_challenge_progress(user, challenge, instance.amount)

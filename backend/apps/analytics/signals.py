from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from apps.progress.models import LevelCompletion, LevelAttempt, HintUsage
from apps.achievements.models import UserAchievement
from apps.challenges.models import ChallengeCompletion
from apps.gamification.models import UserStreak, XPTransaction, CoinTransaction
from apps.leaderboards.models import RankingHistory
from apps.ai_tutor.models import AIConversation, AIMessage, LearningRecommendation

from apps.analytics.services import AnalyticsService
from apps.analytics.models import (
    DailyActivity,
    HintAnalytics,
    TutorAnalytics,
    LevelAnalytics,
    ChallengeAnalytics
)


@receiver(post_save, sender=LevelAttempt)
def on_level_attempt(sender, instance, created: bool, **kwargs) -> None:
    """Updates active learning sessions, daily activity query counters, and level attempts metrics."""
    if created:
        user = instance.user
        today = timezone.localdate()

        # 1. Update DailyActivity queries count
        activity = AnalyticsService.get_or_create_daily_activity(user, today)
        activity.queries_executed += 1
        activity.save()

        # 2. Update active LearningSession attempted count
        session = AnalyticsService.get_or_create_active_learning_session(user)
        session.levels_attempted += 1
        session.save()

        # 3. Update LevelAnalytics total attempts
        lvl_analytics, _ = LevelAnalytics.objects.get_or_create(level=instance.level)
        lvl_analytics.total_attempts += 1
        lvl_analytics.save()

        # 4. Refresh UserAnalytics learning metrics
        AnalyticsService.recalculate_user_analytics(user)


@receiver(post_save, sender=LevelCompletion)
def on_level_completion(sender, instance, created: bool, **kwargs) -> None:
    """Logs completion timeline milestones, increments active session complete counters, and recalibrates level averages."""
    if instance.is_completed:
        user = instance.user
        level = instance.level
        today = timezone.localdate()

        # 1. Update DailyActivity completions
        activity = AnalyticsService.get_or_create_daily_activity(user, today)
        activity.levels_completed += 1
        activity.xp_earned += instance.xp_earned
        activity.coins_earned += instance.coins_earned
        activity.save()

        # 2. Update active LearningSession completed count
        session = AnalyticsService.get_or_create_active_learning_session(user)
        session.levels_completed += 1
        session.save()

        # 3. Update LevelAnalytics averages
        lvl_analytics, _ = LevelAnalytics.objects.get_or_create(level=level)
        lvl_analytics.successful_attempts += 1
        
        # Calculate attempts count to solve
        attempts_count = LevelAttempt.objects.filter(user=user, level=level).count()
        if attempts_count == 1:
            lvl_analytics.first_try_successes += 1
            
        # Recalculate average solve time and attempts
        completions_count = LevelCompletion.objects.filter(level=level, is_completed=True).count()
        if completions_count > 0:
            avg_attempts = LevelAttempt.objects.filter(level=level).count() / completions_count
            avg_time = LevelCompletion.objects.filter(level=level, is_completed=True).aggregate(avg=models.Avg("best_solve_time_seconds"))["avg"] or 0
            lvl_analytics.average_attempts_to_solve = round(avg_attempts, 2)
            lvl_analytics.average_solve_time_seconds = int(avg_time)
        
        lvl_analytics.save()

        # 4. Refresh UserAnalytics learning metrics
        AnalyticsService.recalculate_user_analytics(user)


@receiver(post_save, sender=HintUsage)
def on_hint_used(sender, instance, created: bool, **kwargs) -> None:
    """Logs HintAnalytics audit snapshots and updates level global hint usage counts."""
    if created:
        user = instance.user
        level = instance.level

        # 1. Create HintAnalytics log
        HintAnalytics.objects.create(
            user=user,
            level=level,
            tier=instance.tier_revealed,
            coins_spent=instance.coins_spent,
            xp_penalized=instance.xp_penalized
        )

        # 2. Update LevelAnalytics hints count
        lvl_analytics, _ = LevelAnalytics.objects.get_or_create(level=level)
        lvl_analytics.hint_usage_count += 1
        lvl_analytics.save()

        # 3. Refresh UserAnalytics tutor metrics
        AnalyticsService.recalculate_user_analytics(user)


@receiver(post_save, sender=AIMessage)
def on_tutor_message(sender, instance, created: bool, **kwargs) -> None:
    """Logs tutor message aggregates in TutorAnalytics and increments metrics in UserAnalytics."""
    if created and instance.role == AIMessage.Role.ASSISTANT:
        user = instance.user
        conversation = instance.conversation

        # 1. Update TutorAnalytics for the conversation
        tutor_stat, _ = TutorAnalytics.objects.get_or_create(
            user=user,
            conversation_id=conversation.id
        )
        tutor_stat.message_count += 2  # Increments by 2 (User message + Assistant reply)
        tutor_stat.tokens_used += (instance.tokens_used or 0)
        
        # Calculate response time average
        if instance.response_time_ms:
            tutor_stat.average_response_time_ms = int(
                (tutor_stat.average_response_time_ms + instance.response_time_ms) / 2
            )
        tutor_stat.save()

        # 2. Refresh UserAnalytics tutor metrics
        AnalyticsService.recalculate_user_analytics(user)


@receiver(post_save, sender=AIConversation)
def on_tutor_conversation(sender, instance, created: bool, **kwargs) -> None:
    """Increments tutor sessions when a conversation is initialized."""
    if created:
        AnalyticsService.recalculate_user_analytics(instance.user)


@receiver(post_save, sender=LearningRecommendation)
def on_learning_recommendation(sender, instance, created: bool, **kwargs) -> None:
    """Increments recommendations count on UserAnalytics."""
    if created:
        AnalyticsService.recalculate_user_analytics(instance.user)


@receiver(post_save, sender=ChallengeCompletion)
def on_challenge_completion(sender, instance, created: bool, **kwargs) -> None:
    """Updates daily activity rewards metrics, updates challenge global complete rates, and updates UserAnalytics."""
    if created:
        user = instance.user
        challenge = instance.daily_challenge
        today = timezone.localdate()

        # 1. Update DailyActivity rewards
        activity = AnalyticsService.get_or_create_daily_activity(user, today)
        activity.xp_earned += instance.xp_awarded
        activity.coins_earned += instance.coin_awarded
        activity.save()

        # 2. Update ChallengeAnalytics
        ch_analytics, _ = ChallengeAnalytics.objects.get_or_create(daily_challenge=challenge)
        ch_analytics.total_completions += 1
        
        total_participants = ChallengeCompletion.objects.filter(daily_challenge=challenge).values("user").distinct().count()
        ch_analytics.total_participants = total_participants
        
        # Recalculate completion rate (compared against total platforms users)
        total_users_count = User.objects.filter(is_active=True).count()
        if total_users_count > 0:
            ch_analytics.completion_rate = round((total_participants / total_users_count) * 100, 2)
        
        ch_analytics.save()

        # 3. Refresh UserAnalytics challenge metrics
        AnalyticsService.recalculate_user_analytics(user)


@receiver(post_save, sender=UserAchievement)
def on_achievement_earned(sender, instance, created: bool, **kwargs) -> None:
    """Updates daily activity rewards and UserAnalytics achievements counts."""
    if created:
        user = instance.user
        today = timezone.localdate()

        # Update DailyActivity rewards
        activity = AnalyticsService.get_or_create_daily_activity(user, today)
        activity.xp_earned += instance.xp_awarded
        activity.coins_earned += instance.coin_awarded
        activity.save()

        # Refresh UserAnalytics
        AnalyticsService.recalculate_user_analytics(user)


@receiver(post_save, sender=UserStreak)
def on_streak_updated(sender, instance, created: bool, **kwargs) -> None:
    """Propagates streaking values updates directly to UserAnalytics."""
    if not created:
        AnalyticsService.recalculate_user_analytics(instance.user)


@receiver(post_save, sender=RankingHistory)
def on_ranking_history(sender, instance, created: bool, **kwargs) -> None:
    """Recalculates leaderboard rankings metrics in UserAnalytics."""
    if created:
        AnalyticsService.recalculate_user_analytics(instance.user)

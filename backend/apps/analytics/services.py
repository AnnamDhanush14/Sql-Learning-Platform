import datetime
import logging
from typing import Dict, Any, Optional
from django.db import transaction
from django.db.models import Avg, Sum, Count, Min, Max, Q
from django.utils import timezone
from django.contrib.auth import get_user_model

from apps.levels.models import Level
from apps.progress.models import LevelCompletion, LevelAttempt, HintUsage
from apps.achievements.models import UserAchievement
from apps.challenges.models import DailyChallenge, ChallengeCompletion
from apps.gamification.models import UserStreak
from apps.leaderboards.models import RankingHistory
from apps.ai_tutor.models import AIConversation, AIMessage, LearningRecommendation

from apps.analytics.models import (
    UserAnalytics,
    DailyActivity,
    LearningSession,
    HintAnalytics,
    TutorAnalytics,
    LevelAnalytics,
    ChallengeAnalytics
)

logger = logging.getLogger(__name__)
User = get_user_model()


class AnalyticsService:
    """Service layer managing learning metrics aggregations, sessions state machines, and insights telemetry."""

    @classmethod
    def get_or_create_user_analytics(cls, user: User) -> UserAnalytics:
        """Gets or creates the aggregated user analytics profile cache."""
        analytics, _ = UserAnalytics.objects.get_or_create(user=user)
        return analytics

    @classmethod
    def get_or_create_daily_activity(cls, user: User, date_val: datetime.date) -> DailyActivity:
        """Gets or creates the daily activity bucket for a specific date."""
        activity, _ = DailyActivity.objects.get_or_create(user=user, date=date_val)
        return activity

    @classmethod
    @transaction.atomic
    def get_or_create_active_learning_session(cls, user: User) -> LearningSession:
        """Coordinates active session states. Closes old sessions if idle > 2 hours and starts a new one."""
        now_time = timezone.now()
        idle_threshold = now_time - datetime.timedelta(hours=2)

        # Retrieve current active session
        session = LearningSession.objects.filter(user=user, is_active=True).first()

        if session:
            # Check if session is idle
            # If session was updated or started over 2 hours ago, mark it closed and start a new one
            # We check attempts or completions timestamps or fallback to start_time check
            last_activity = session.start_time
            # Try to get last attempt for user within this session range
            last_attempt = LevelAttempt.objects.filter(user=user).order_by("-attempted_at").first()
            if last_attempt:
                last_activity = last_attempt.attempted_at

            if last_activity < idle_threshold:
                # Close idle session
                session = LearningSession.objects.select_for_update().get(id=session.id)
                session.is_active = False
                session.end_time = now_time
                session.duration_seconds = int((now_time - session.start_time).total_seconds())
                session.save()
                
                # Create a new session
                session = LearningSession.objects.create(
                    user=user,
                    start_time=now_time,
                    is_active=True
                )
                # Increment total sessions count
                analytics = cls.get_or_create_user_analytics(user)
                analytics.total_sessions += 1
                analytics.save()
        else:
            # Create a brand new session
            session = LearningSession.objects.create(
                user=user,
                start_time=now_time,
                is_active=True
            )
            # Increment total sessions count
            analytics = cls.get_or_create_user_analytics(user)
            analytics.total_sessions += 1
            analytics.save()

        return session

    @classmethod
    @transaction.atomic
    def recalculate_user_analytics(cls, user: User) -> UserAnalytics:
        """Recalculates user aggregated stats from direct database logs."""
        analytics = cls.get_or_create_user_analytics(user)
        
        # Lock record
        analytics = UserAnalytics.objects.select_for_update().get(id=analytics.id)

        # 1. User metrics
        analytics.levels_completed = LevelCompletion.objects.filter(user=user, is_completed=True).count()
        analytics.challenges_completed = ChallengeCompletion.objects.filter(user=user).count()
        analytics.achievements_earned = UserAchievement.objects.filter(user=user).count()
        
        # Streaks
        streak = UserStreak.objects.filter(user=user).first()
        if streak:
            analytics.current_streak = streak.current_streak
            analytics.longest_streak = streak.longest_streak

        # Sessions duration
        session_time = LearningSession.objects.filter(user=user).aggregate(total=Sum("duration_seconds"))["total"] or 0
        # If there's an active session, add active run time
        active_session = LearningSession.objects.filter(user=user, is_active=True).first()
        if active_session:
            active_duration = int((timezone.now() - active_session.start_time).total_seconds())
            session_time += active_duration
        analytics.total_time_spent = session_time

        # 2. Learning metrics
        completions = LevelCompletion.objects.filter(user=user, is_completed=True)
        total_completed = completions.count()
        
        if total_completed > 0:
            # Average attempts to complete solved levels
            completed_level_ids = completions.values_list("level_id", flat=True)
            attempts_on_completed = LevelAttempt.objects.filter(user=user, level_id__in=completed_level_ids)
            total_attempts_on_completed = attempts_on_completed.count()
            analytics.average_attempts_per_level = round(total_attempts_on_completed / total_completed, 2)
            
            # First try success rate
            # Count solved levels with exactly 1 attempt total
            first_try_successes = 0
            for lvl_id in completed_level_ids:
                if LevelAttempt.objects.filter(user=user, level_id=lvl_id).count() == 1:
                    first_try_successes += 1
            analytics.first_try_success_rate = round((first_try_successes / total_completed) * 100, 2)

            # Average completion solve time
            avg_time = completions.aggregate(avg=Avg("best_solve_time_seconds"))["avg"] or 0.0
            analytics.average_completion_time = round(avg_time, 2)
        else:
            analytics.average_attempts_per_level = 0.00
            analytics.first_try_success_rate = 0.00
            analytics.average_completion_time = 0.00

        # Hint usage rate
        # Total hint count divided by total completions
        hints_count = HintUsage.objects.filter(user=user).count()
        if total_completed > 0:
            analytics.hint_usage_rate = round((hints_count / total_completed) * 100, 2)
        else:
            analytics.hint_usage_rate = 0.00

        # 3. Tutor metrics
        analytics.tutor_sessions = AIConversation.objects.filter(user=user).count()
        analytics.tutor_messages = AIMessage.objects.filter(user=user, role=AIMessage.Role.ASSISTANT).count()
        analytics.hints_requested = hints_count
        analytics.recommendations_generated = LearningRecommendation.objects.filter(user=user).count()

        # 4. Challenge metrics
        # Completion rate = total completed / total challenges active on their active days (or defaults)
        total_challenges_count = DailyChallenge.objects.count()
        if total_challenges_count > 0:
            analytics.completion_rate = round((analytics.challenges_completed / total_challenges_count) * 100, 2)
        else:
            analytics.completion_rate = 0.00

        # 5. Leaderboard metrics
        rank_history = RankingHistory.objects.filter(user=user)
        if rank_history.exists():
            analytics.best_rank = rank_history.aggregate(best=Min("rank"))["best"] or 0
            analytics.average_rank = round(rank_history.aggregate(avg=Avg("rank"))["avg"] or 0.0, 2)
        else:
            analytics.best_rank = 0
            analytics.average_rank = 0.00

        analytics.save()
        return analytics

    @classmethod
    def get_dashboard_analytics(cls, user: User) -> Dict[str, Any]:
        """Assembles high-level summary KPIs and active metrics for main dashboard display."""
        # Force a refresh of user analytics
        analytics = cls.recalculate_user_analytics(user)
        
        # Get latest active levels unlocked
        from apps.progress.models import UserProgress
        progress, _ = UserProgress.objects.get_or_create(user=user)
        current_level_num = progress.current_level.id if progress.current_level else 1

        # Get latest daily activities
        recent_activity = DailyActivity.objects.filter(user=user).order_by("-date")[:7]
        activity_data = [
            {
                "date": str(act.date),
                "levels_completed": act.levels_completed,
                "queries_executed": act.queries_executed,
                "xp_earned": act.xp_earned
            }
            for act in recent_activity
        ]

        return {
            "summary": {
                "platform_level": user.wallet.platform_level if hasattr(user, "wallet") else 1,
                "xp_balance": user.wallet.xp_balance if hasattr(user, "wallet") else 0,
                "coin_balance": user.wallet.coin_balance if hasattr(user, "wallet") else 0,
                "current_level": current_level_num,
                "completion_percentage": float(progress.completion_percentage)
            },
            "kpis": {
                "total_time_spent": analytics.total_time_spent,
                "levels_completed": analytics.levels_completed,
                "challenges_completed": analytics.challenges_completed,
                "achievements_earned": analytics.achievements_earned,
                "current_streak": analytics.current_streak,
                "longest_streak": analytics.longest_streak
            },
            "activity_timeline": activity_data
        }

    @classmethod
    def get_personal_statistics(cls, user: User) -> Dict[str, Any]:
        """Compiles detailed personal stats, comparing progress rates against the community averages."""
        analytics = cls.recalculate_user_analytics(user)
        
        # Community aggregates
        global_averages = UserAnalytics.objects.aggregate(
            avg_xp=Avg("user__wallet__xp_balance"),
            avg_completions=Avg("levels_completed"),
            avg_streak=Avg("longest_streak")
        )

        return {
            "personal": {
                "xp": user.wallet.xp_balance if hasattr(user, "wallet") else 0,
                "levels_completed": analytics.levels_completed,
                "longest_streak": analytics.longest_streak,
                "achievements_earned": analytics.achievements_earned,
                "best_rank": analytics.best_rank
            },
            "community_averages": {
                "avg_xp": round(global_averages["avg_xp"] or 0.0, 1),
                "avg_completions": round(global_averages["avg_completions"] or 0.0, 1),
                "avg_streak": round(global_averages["avg_streak"] or 0.0, 1)
            }
        }

    @classmethod
    def get_learning_insights(cls, user: User) -> Dict[str, Any]:
        """Provides cognitive insights focusing on success rates, average solve times, and attempts maps."""
        analytics = cls.recalculate_user_analytics(user)

        # Most difficult category based on attempts count of failures
        # Lookup failed attempts grouped by level category
        failed_attempts = LevelAttempt.objects.filter(user=user, is_correct=False).select_related("level")
        category_errors = {}
        for att in failed_attempts:
            cat = att.level.sql_category or "Other"
            category_errors[cat] = category_errors.get(cat, 0) + 1

        struggling_concept = "None"
        if category_errors:
            struggling_concept = max(category_errors, key=category_errors.get)

        return {
            "metrics": {
                "average_attempts_per_level": float(analytics.average_attempts_per_level),
                "first_try_success_rate": float(analytics.first_try_success_rate),
                "average_completion_time_seconds": float(analytics.average_completion_time),
                "hint_usage_rate": float(analytics.hint_usage_rate)
            },
            "insights": {
                "struggling_concept": struggling_concept,
                "recommendation": f"Focus on exercises tagged under '{struggling_concept}' to build syntax proficiency." if struggling_concept != "None" else "Keep progressing! Your concepts success rates are balanced."
            }
        }

    @classmethod
    def get_tutor_insights(cls, user: User) -> Dict[str, Any]:
        """Extracts AI Socratic interaction insights, including tokens totals and recommended topic lists."""
        analytics = cls.recalculate_user_analytics(user)

        # Fetch latest recommendation concepts list
        recommendations = LearningRecommendation.objects.filter(user=user).order_by("-created_at")[:3]
        concept_list = [rec.concept_name for rec in recommendations]

        return {
            "metrics": {
                "tutor_sessions": analytics.tutor_sessions,
                "tutor_messages": analytics.tutor_messages,
                "hints_requested": analytics.hints_requested,
                "recommendations_generated": analytics.recommendations_generated
            },
            "focus_areas": concept_list,
            "socratic_coaching_engagement": "High" if analytics.tutor_messages > 15 else ("Moderate" if analytics.tutor_messages > 5 else "Low")
        }

    @classmethod
    def get_challenge_insights(cls, user: User) -> Dict[str, Any]:
        """Analyzes Daily Challenge completion percentages, streak rates, and historical logs."""
        analytics = cls.recalculate_user_analytics(user)

        return {
            "metrics": {
                "challenges_completed": analytics.challenges_completed,
                "completion_rate": float(analytics.completion_rate),
                "streak_rate": float(analytics.streak_rate)
            },
            "status": "Elite Challenger" if analytics.challenges_completed > 20 else ("Active Challenger" if analytics.challenges_completed > 5 else "Beginner Challenger")
        }

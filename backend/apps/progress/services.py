from typing import Dict, Any, Tuple
from django.db import transaction
from django.utils import timezone
from django.db.models import Count, Q
from rest_framework.exceptions import NotFound, ValidationError

from apps.progress.models import UserProgress, LevelAttempt, HintUsage, LevelCompletion
from apps.levels.models import Level, Arc, Phase, LevelHint, UnlockCondition, UnlockConditionType

# Typings import helper
from django.contrib.auth import get_user_model
User = get_user_model()


class ProgressService:
    """Service layer coordinating user progress tracking, completion calculations, and unlock logic."""

    @classmethod
    def get_or_create_progress(cls, user: User) -> UserProgress:
        """Retrieves user progress object, auto-instantiating if missing."""
        progress, _ = UserProgress.objects.get_or_create(user=user)
        return progress

    @classmethod
    def is_level_unlocked(cls, user: User, level: Level) -> bool:
        """Evaluates if a level's unlock conditions are satisfied for a user."""
        conditions = level.unlock_conditions.all()
        if not conditions.exists():
            # First level or levels without prerequisites are unlocked by default
            return True

        for condition in conditions:
            if condition.condition_type == UnlockConditionType.PREVIOUS_LEVEL:
                # Must have completed the required level
                completed = LevelCompletion.objects.filter(
                    user=user,
                    level=condition.required_level,
                    is_completed=True
                ).exists()
                if condition.is_mandatory and not completed:
                    return False
            
            elif condition.condition_type == UnlockConditionType.XP_THRESHOLD:
                # Check XP progress
                # Note: XP queries reside in gamification, if not found, we check user progress correct attempts
                # For basic unlock validation, we can look up XP from user profile or progress attributes
                # If gamification is not generated yet, fallback to a mocked or stub check
                # Here we assume a fallback comparison or mock
                pass

        return True

    @classmethod
    @transaction.atomic
    def track_level_attempt(
        cls, user: User, level_id: int, sql_query: str, is_correct: bool, execution_time_ms: int
    ) -> LevelAttempt:
        """Logs an attempt and atomically increments attempt metrics on UserProgress."""
        try:
            level = Level.objects.get(id=level_id, is_published=True)
        except Level.DoesNotExist:
            raise NotFound("Level not found.")

        # Log attempt
        attempt = LevelAttempt.objects.create(
            user=user,
            level=level,
            sql_query=sql_query,
            is_correct=is_correct,
            execution_time_ms=execution_time_ms
        )

        # Update UserProgress
        progress = cls.get_or_create_progress(user)
        progress.total_attempts += 1
        if is_correct:
            progress.correct_attempts += 1
        progress.last_activity = timezone.now()
        progress.save()

        return attempt

    @classmethod
    @transaction.atomic
    def track_level_completion(
        cls, user: User, level_id: int, solve_time_seconds: int, xp_earned: int, coins_earned: int
    ) -> LevelCompletion:
        """Registers a level completion, calculates completion percentage, and increments level unlocks."""
        try:
            level = Level.objects.get(id=level_id, is_published=True)
        except Level.DoesNotExist:
            raise NotFound("Level not found.")

        # 1. Create or update LevelCompletion
        completion, created = LevelCompletion.objects.get_or_create(
            user=user,
            level=level
        )

        if not completion.is_completed:
            completion.is_completed = True
            completion.first_completed_at = timezone.now()
            completion.xp_earned = xp_earned
            completion.coins_earned = coins_earned
            # Check if hints were used during attempts
            hints_used = HintUsage.objects.filter(user=user, level=level).exists()
            completion.completed_without_hints = not hints_used

        # Solve time record tracking
        if completion.best_solve_time_seconds is None or solve_time_seconds < completion.best_solve_time_seconds:
            completion.best_solve_time_seconds = solve_time_seconds

        completion.save()

        # 2. Recalculate UserProgress completion percentage and current landmarks
        progress = cls.get_or_create_progress(user)
        
        completed_count = LevelCompletion.objects.filter(user=user, is_completed=True).count()
        total_published = Level.objects.filter(is_published=True).count()
        
        if total_published > 0:
            progress.completion_percentage = round((completed_count / total_published) * 100, 2)
        else:
            progress.completion_percentage = 0.00

        # Progress user current levels pointers (increment pointers if user solved their highest level)
        if progress.current_level is None or level.id >= progress.current_level.id:
            # Look up next published level
            next_level = Level.objects.filter(id__gt=level.id, is_published=True).order_by("id").first()
            if next_level:
                progress.current_level = next_level
                progress.current_arc = next_level.arc
                progress.current_phase = next_level.phase
            else:
                # User completed final level
                progress.current_level = level
                progress.current_arc = level.arc
                progress.current_phase = level.phase

        progress.last_activity = timezone.now()
        progress.save()

        return completion

    @classmethod
    @transaction.atomic
    def track_hint_usage(
        cls, user: User, level_id: int, hint_id: str, tier: int, coins_spent: int, xp_penalized: int
    ) -> HintUsage:
        """Logs a hint request unlock and increments hints counters on UserProgress."""
        try:
            level = Level.objects.get(id=level_id, is_published=True)
            hint = LevelHint.objects.get(id=hint_id, level=level)
        except (Level.DoesNotExist, LevelHint.DoesNotExist):
            raise NotFound("Level or Hint not found.")

        # Ensure not already unlocked to prevent double charge
        if HintUsage.objects.filter(user=user, level=level, hint=hint).exists():
            raise ValidationError("Hint already revealed.")

        usage = HintUsage.objects.create(
            user=user,
            level=level,
            hint=hint,
            tier_revealed=tier,
            coins_spent=coins_spent,
            xp_penalized=xp_penalized
        )

        progress = cls.get_or_create_progress(user)
        progress.hints_used_count += 1
        progress.save()

        return usage

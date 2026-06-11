from decimal import Decimal
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.progress.models import UserProgress, LevelAttempt, HintUsage, LevelCompletion
from apps.progress.services import ProgressService
from apps.levels.models import Arc, Phase, Level, LevelHint, HintTierChoices, DifficultyChoices

User = get_user_model()


class ProgressTests(APITestCase):
    """Integrates tests verifying user progress updates, signal auto-creation, completions, and stats."""

    def setUp(self) -> None:
        self.summary_url = reverse("progress:progress_summary")
        self.current_url = reverse("progress:progress_current")
        self.stats_url = reverse("progress:progress_statistics")
        self.attempts_url = reverse("progress:progress_attempts")
        self.hints_url = reverse("progress:progress_hints")

        # Create level framework
        self.arc = Arc.objects.create(
            id=1, name="Arc 1", slug="arc-1", subtitle="", story_setting="",
            description="", difficulty_label="", order_index=1, level_range_start=1, level_range_end=5
        )
        self.phase = Phase.objects.create(
            id=1, arc=self.arc, name="Phase 1", slug="phase-1", description="",
            theme="", phase_number=1, level_range_start=1, level_range_end=5, order_index=1
        )
        self.level_1 = Level.objects.create(
            id=1, arc=self.arc, phase=self.phase, title="Level 1", slug="level-1",
            story_scenario="", question_text="", learning_objective="",
            difficulty=DifficultyChoices.BEGINNER, difficulty_label="",
            xp_reward=50, coin_reward=10, order_index=1, is_published=True
        )
        self.level_2 = Level.objects.create(
            id=2, arc=self.arc, phase=self.phase, title="Level 2", slug="level-2",
            story_scenario="", question_text="", learning_objective="",
            difficulty=DifficultyChoices.BEGINNER, difficulty_label="",
            xp_reward=60, coin_reward=10, order_index=2, is_published=True
        )

        self.hint = LevelHint.objects.create(
            level=self.level_1,
            tier=HintTierChoices.VAGUE,
            hint_text="Hint...",
            xp_penalty=0,
            coin_cost=0
        )

        # Create user (triggers UserProgress auto-creation signal)
        self.user = User.objects.create_user(
            username="student_progress",
            email="progress@sqlmentor.dev",
            password="SecurePassword123!"
        )

        # Authenticate client
        from rest_framework_simplejwt.tokens import RefreshToken
        jwt_token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jwt_token.access_token}")

    def test_progress_auto_creation_signal(self) -> None:
        progress = UserProgress.objects.filter(user=self.user).first()
        self.assertIsNotNone(progress)
        self.assertEqual(progress.completion_percentage, Decimal("0.00"))

    def test_get_progress_summary_success(self) -> None:
        response = self.client.get(self.summary_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(response.data["data"]["total_attempts"], 0)

    def test_track_level_attempt_updates_summary(self) -> None:
        # 1. Track incorrect attempt
        ProgressService.track_level_attempt(
            user=self.user,
            level_id=self.level_1.id,
            sql_query="SELECT * FROM table;",
            is_correct=False,
            execution_time_ms=10
        )
        
        # 2. Track correct attempt
        ProgressService.track_level_attempt(
            user=self.user,
            level_id=self.level_1.id,
            sql_query="SELECT id FROM table;",
            is_correct=True,
            execution_time_ms=12
        )

        response = self.client.get(self.summary_url)
        self.assertEqual(response.data["data"]["total_attempts"], 2)
        self.assertEqual(response.data["data"]["correct_attempts"], 1)

    def test_track_level_completion_updates_percentage_and_current_level(self) -> None:
        # Complete Level 1
        ProgressService.track_level_completion(
            user=self.user,
            level_id=self.level_1.id,
            solve_time_seconds=30,
            xp_earned=50,
            coins_earned=10
        )

        # Completion percentage: 1 completed out of 2 total published = 50.00%
        progress = UserProgress.objects.get(user=self.user)
        self.assertEqual(progress.completion_percentage, Decimal("50.00"))
        
        # Current level should shift to level 2
        self.assertEqual(progress.current_level, self.level_2)

        # GET current level API
        response = self.client.get(self.current_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["current_level_id"], 2)

    def test_track_hint_usage(self) -> None:
        ProgressService.track_hint_usage(
            user=self.user,
            level_id=self.level_1.id,
            hint_id=self.hint.id,
            tier=HintTierChoices.VAGUE,
            coins_spent=10,
            xp_penalized=0
        )

        progress = UserProgress.objects.get(user=self.user)
        self.assertEqual(progress.hints_used_count, 1)

        # GET hint usages log
        response = self.client.get(self.hints_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["count"], 1)

    def test_statistics_calculation_success(self) -> None:
        # 1. Failed attempt on Level 1
        ProgressService.track_level_attempt(self.user, self.level_1.id, "SELECT", False, 5)
        # 2. Correct attempt on Level 1 (makes 1st try complete = False)
        ProgressService.track_level_attempt(self.user, self.level_1.id, "SELECT ID", True, 5)
        ProgressService.track_level_completion(self.user, self.level_1.id, 20, 50, 10)

        # 3. Correct attempt on Level 2 (1st try complete = True)
        ProgressService.track_level_attempt(self.user, self.level_2.id, "SELECT ID FROM TABLE", True, 5)
        ProgressService.track_level_completion(self.user, self.level_2.id, 10, 60, 10)

        response = self.client.get(self.stats_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["total_completed"], 2)
        # Level 2 is correct in 1 attempt. Level 1 took 2 attempts.
        self.assertEqual(response.data["data"]["first_try_completions"], 1)
        # 2 correct attempts out of 3 total attempts = 66.67% accuracy
        self.assertEqual(response.data["data"]["accuracy_percentage"], 66.67)

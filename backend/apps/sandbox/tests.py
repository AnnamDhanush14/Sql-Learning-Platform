from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.levels.models import Arc, Phase, Level, ExpectedOutput, AcceptedSolution, DifficultyChoices
from apps.progress.models import LevelCompletion, HintUsage, LevelHint
from apps.gamification.models import UserWallet, XPTransaction, CoinTransaction
from apps.gamification.services import GamificationService
from apps.achievements.models import Achievement, UserAchievement, TriggerType
from apps.sandbox.models import QuerySubmission, QueryExecution, ValidationResult
from apps.sandbox.services import SandboxService
from apps.sandbox.validators import SQLValidator

User = get_user_model()


class SandboxTests(APITestCase):
    """Integrates tests verifying sandbox executions, AST security blocks, comparative grading, and progress updates."""

    def setUp(self) -> None:
        self.execute_url = reverse("sandbox:execute_query")
        self.validate_url = reverse("sandbox:validate_query")
        self.submit_url = reverse("sandbox:submit_solution")
        self.submissions_history_url = reverse("sandbox:submission_history")
        self.executions_history_url = reverse("sandbox:execution_history")

        # 1. Create campaign structures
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
            xp_reward=100, coin_reward=30, xp_first_try_bonus=20, xp_speed_bonus=15,
            xp_hint_penalty_1=5, xp_hint_penalty_2=10, xp_hint_penalty_3=15,
            time_limit_seconds=60, order_index=1, is_published=True
        )

        # 2. Setup level expected output
        self.expected = ExpectedOutput.objects.create(
            level=self.level_1,
            expected_columns=["id", "name"],
            expected_rows=[
                {"id": 1, "name": "Alice"},
                {"id": 2, "name": "Bob"}
            ],
            row_count=2,
            match_strategy="order_insensitive",
            column_order_matters=False,
            reference_solution="SELECT id, name FROM users;"
        )

        # 3. Create User
        self.user = User.objects.create_user(
            username="sql_tester",
            email="tester@sqlmentor.dev",
            password="SecurePassword123!"
        )
        self.wallet = GamificationService.get_or_create_wallet(self.user)

        # 4. Authenticate
        from rest_framework_simplejwt.tokens import RefreshToken
        jwt_token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jwt_token.access_token}")

    def test_allowed_select_query_validation(self) -> None:
        """Verifies that SELECT queries are marked valid, while DDL/DML keywords are blocked."""
        # Valid SELECT
        is_valid, errors = SandboxService.validate_sql(self.user, "SELECT id, name FROM employees;")
        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)

        # Blocked INSERT
        is_valid, errors = SandboxService.validate_sql(self.user, "INSERT INTO employees VALUES (1, 'Alice');")
        self.assertFalse(is_valid)
        self.assertIn("Blocked SQL syntax: keyword 'INSERT' is forbidden.", errors[0])

        # Blocked DROP
        is_valid, errors = SandboxService.validate_sql(self.user, "DROP TABLE employees;")
        self.assertFalse(is_valid)
        self.assertIn("Blocked SQL syntax: keyword 'DROP' is forbidden.", errors[0])

    def test_validate_endpoint(self) -> None:
        """Verifies validating a query via REST API."""
        response = self.client.post(self.validate_url, {"sql_query": "SELECT * FROM users;"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["data"]["is_valid"])

        response = self.client.post(self.validate_url, {"sql_query": "DELETE FROM users;"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data["data"]["is_valid"])

    def test_result_comparison_scenarios(self) -> None:
        """Verifies exact matches, order-insensitive comparisons, and subset strategies."""
        # 1. Matches order-insensitive
        actual_cols = ["id", "name"]
        actual_rows = [(2, "Bob"), (1, "Alice")]
        self.assertTrue(SandboxService.compare_results(actual_cols, actual_rows, self.expected))

        # 2. Fails columns set mismatch
        actual_cols = ["id", "username"]
        actual_rows = [(2, "Bob"), (1, "Alice")]
        self.assertFalse(SandboxService.compare_results(actual_cols, actual_rows, self.expected))

        # 3. Exact matching strategy verification
        self.expected.match_strategy = "exact"
        self.expected.save()
        # Mismatch order must fail
        actual_cols = ["id", "name"]
        actual_rows = [(2, "Bob"), (1, "Alice")]
        self.assertFalse(SandboxService.compare_results(actual_cols, actual_rows, self.expected))
        # Correct order matches
        actual_rows_correct = [(1, "Alice"), (2, "Bob")]
        self.assertTrue(SandboxService.compare_results(actual_cols, actual_rows_correct, self.expected))

    def test_submission_grading_rewards_calculation(self) -> None:
        """Verifies grading calculates first-try bonus, speed bonus, hint penalties, and updates wallet balances."""
        # Mock actual execution output
        original_execute = SandboxService.execute_query
        
        def mock_execute(user, sql, context, submission=None):
            execution = QueryExecution.objects.create(
                user=user, submission=submission, sql_query=sql,
                execution_context=context, was_blocked=False, is_success=True, execution_time_ms=10
            )
            ValidationResult.objects.create(query_execution=execution, is_valid=True)
            return ["id", "name"], [(1, "Alice"), (2, "Bob")], None, execution

        SandboxService.execute_query = mock_execute
        try:
            # Solve level on first attempt (attempt_number=1) with speed_bonus (solve_time <= 60)
            submission = SandboxService.submit_solution(
                user=self.user,
                level_id=self.level_1.id,
                sql_query="SELECT id, name FROM users;",
                solve_time_seconds=20
            )
            self.assertTrue(submission.is_correct)
            self.assertEqual(submission.attempt_number, 1)
            # Expected rewards: 100 base + 20 first try + 15 speed = 135 XP
            self.assertEqual(submission.xp_earned, 135)
            self.assertEqual(submission.coins_earned, 30)

            # Check wallet caches
            self.wallet.refresh_from_db()
            self.assertEqual(self.wallet.xp_balance, 135)
            self.assertEqual(self.wallet.coin_balance, 30)

            # Verify progress completion recorded
            completion = LevelCompletion.objects.filter(user=self.user, level=self.level_1).first()
            self.assertIsNotNone(completion)
            self.assertTrue(completion.is_completed)

        finally:
            SandboxService.execute_query = original_execute

    def test_submission_grading_hint_penalties(self) -> None:
        """Verifies that used hints penalize the earned XP appropriately."""
        # Log hints used
        hint = LevelHint.objects.create(level=self.level_1, tier=1, hint_text="Hint 1")
        HintUsage.objects.create(user=self.user, level=self.level_1, hint=hint, tier_revealed=1)

        original_execute = SandboxService.execute_query
        def mock_execute(user, sql, context, submission=None):
            execution = QueryExecution.objects.create(
                user=user, submission=submission, sql_query=sql,
                execution_context=context, was_blocked=False, is_success=True, execution_time_ms=10
            )
            ValidationResult.objects.create(query_execution=execution, is_valid=True)
            return ["id", "name"], [(1, "Alice"), (2, "Bob")], None, execution

        SandboxService.execute_query = mock_execute
        try:
            # Solve level on second attempt (no first try bonus) and slow solve (no speed bonus)
            QuerySubmission.objects.create(
                user=self.user, level=self.level_1, sql_query="wrong query", is_correct=False, attempt_number=1
            )

            submission = SandboxService.submit_solution(
                user=self.user,
                level_id=self.level_1.id,
                sql_query="SELECT id, name FROM users;",
                solve_time_seconds=100
            )
            self.assertTrue(submission.is_correct)
            self.assertEqual(submission.attempt_number, 2)
            # Expected rewards: 100 base - 5 hint penalty = 95 XP
            self.assertEqual(submission.xp_earned, 95)
            self.assertEqual(submission.coins_earned, 30)

        finally:
            SandboxService.execute_query = original_execute

    def test_correct_submission_integration_trigger(self) -> None:
        """Verifies that a correct submission triggers achievement unlocks and challenges evaluations."""
        # Create an achievement for N levels completed
        achievement = Achievement.objects.create(
            slug="first-solve",
            name="First Solve",
            description="",
            icon_name="",
            trigger_type=TriggerType.LEVEL_COMPLETE_COUNT,
            trigger_threshold=1
        )

        original_execute = SandboxService.execute_query
        def mock_execute(user, sql, context, submission=None):
            execution = QueryExecution.objects.create(
                user=user, submission=submission, sql_query=sql,
                execution_context=context, was_blocked=False, is_success=True, execution_time_ms=10
            )
            ValidationResult.objects.create(query_execution=execution, is_valid=True)
            return ["id", "name"], [(1, "Alice"), (2, "Bob")], None, execution

        SandboxService.execute_query = mock_execute
        try:
            # Submit via API
            response = self.client.post(
                self.submit_url,
                {
                    "level_id": self.level_1.id,
                    "sql_query": "SELECT id, name FROM users;",
                    "solve_time_seconds": 30
                }
            )
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertTrue(response.data["data"]["is_correct"])

            # Verify achievement unlocked automatically via signals
            has_achievement = UserAchievement.objects.filter(user=self.user, achievement=achievement).exists()
            self.assertTrue(has_achievement)

        finally:
            SandboxService.execute_query = original_execute

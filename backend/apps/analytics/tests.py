import datetime
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.levels.models import Arc, Phase, Level, LevelHint, HintTierChoices, DifficultyChoices
from apps.progress.models import LevelCompletion, LevelAttempt, HintUsage
from apps.achievements.models import Achievement, UserAchievement, AchievementCategory, TriggerType
from apps.challenges.models import DailyChallenge, ChallengeCompletion, ChallengeType
from apps.gamification.models import UserWallet, UserStreak, XPTransaction, CoinTransaction, XPTransactionType, CoinTransactionType
from apps.leaderboards.models import RankingHistory, LeaderboardType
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
from apps.analytics.services import AnalyticsService

User = get_user_model()


class AnalyticsTests(APITestCase):
    """Integrates tests verifying analytics models, signal aggregations, insights, and timelines pagination."""

    def setUp(self) -> None:
        # Create user
        self.user = User.objects.create_user(
            username="student_analytics",
            email="analytics@sqlmentor.dev",
            password="SecurePassword123!"
        )

        # Setup level framework
        self.arc = Arc.objects.create(
            id=1, name="Arc 1", slug="arc-1", subtitle="", story_setting="",
            description="", difficulty_label="", order_index=1, level_range_start=1, level_range_end=5
        )
        self.phase = Phase.objects.create(
            id=1, arc=self.arc, name="Phase 1", slug="phase-1", description="",
            theme="", phase_number=1, level_range_start=1, level_range_end=5, order_index=1
        )
        self.level = Level.objects.create(
            id=1, arc=self.arc, phase=self.phase, title="Level 1", slug="level-1",
            story_scenario="Retrieve all rows", question_text="SELECT * FROM table;",
            learning_objective="SELECT query", difficulty=DifficultyChoices.BEGINNER, difficulty_label="",
            xp_reward=50, coin_reward=10, order_index=1, is_published=True
        )

        self.hint = LevelHint.objects.create(
            level=self.level,
            tier=HintTierChoices.VAGUE,
            hint_text="Hint...",
            xp_penalty=5,
            coin_cost=15
        )

        # Initialize wallet and streak
        self.wallet = UserWallet.objects.create(user=self.user, xp_balance=100, coin_balance=50)
        self.streak = UserStreak.objects.create(user=self.user, current_streak=5, longest_streak=10)

        # Authenticate client
        from rest_framework_simplejwt.tokens import RefreshToken
        jwt_token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jwt_token.access_token}")

    def test_signals_aggregate_attempts_and_completions(self) -> None:
        today = datetime.date.today()

        # 1. Trigger LevelAttempt save signal
        attempt = LevelAttempt.objects.create(
            user=self.user,
            level=self.level,
            sql_query="SELECT * FROM table;",
            is_correct=False,
            execution_time_ms=15
        )

        # Verify DailyActivity queries count
        activity = DailyActivity.objects.get(user=self.user, date=today)
        self.assertEqual(activity.queries_executed, 1)

        # Verify active LearningSession created and counts
        session = LearningSession.objects.filter(user=self.user, is_active=True).first()
        self.assertIsNotNone(session)
        self.assertEqual(session.levels_attempted, 1)

        # Verify LevelAnalytics counts
        lvl_analytics = LevelAnalytics.objects.get(level=self.level)
        self.assertEqual(lvl_analytics.total_attempts, 1)

        # 2. Trigger LevelCompletion save signal
        LevelCompletion.objects.create(
            user=self.user,
            level=self.level,
            is_completed=True,
            solve_time_seconds=30,
            xp_earned=50,
            coins_earned=10
        )

        # Verify UserAnalytics level completion counts
        analytics = UserAnalytics.objects.get(user=self.user)
        self.assertEqual(analytics.levels_completed, 1)
        self.assertEqual(analytics.current_streak, 5)

        # Verify session level complete count increments
        session.refresh_from_db()
        self.assertEqual(session.levels_completed, 1)

        # Verify DailyActivity completions count
        activity.refresh_from_db()
        self.assertEqual(activity.levels_completed, 1)
        self.assertEqual(activity.xp_earned, 50)
        self.assertEqual(activity.coins_earned, 10)

    def test_hint_usage_signals_logging(self) -> None:
        # Trigger HintUsage signal
        HintUsage.objects.create(
            user=self.user,
            level=self.level,
            hint=self.hint,
            tier_revealed=1,
            coins_spent=15,
            xp_penalized=5
        )

        # Verify HintAnalytics logged
        hint_log = HintAnalytics.objects.filter(user=self.user, level=self.level).first()
        self.assertIsNotNone(hint_log)
        self.assertEqual(hint_log.tier, 1)

        # Verify UserAnalytics counts
        analytics = UserAnalytics.objects.get(user=self.user)
        self.assertEqual(analytics.hints_requested, 1)

    def test_tutor_signals_logging(self) -> None:
        # Start tutor conversation
        conv = AIConversation.objects.create(
            user=self.user,
            level=self.level,
            model_used="llama3:8b",
            backend_used="ollama",
            is_active=True
        )

        # Post reply from assistant
        AIMessage.objects.create(
            conversation=conv,
            user=self.user,
            role=AIMessage.Role.ASSISTANT,
            content="Answer...",
            tokens_used=100,
            response_time_ms=500
        )

        # Verify TutorAnalytics updated
        tutor_log = TutorAnalytics.objects.get(user=self.user, conversation_id=conv.id)
        self.assertEqual(tutor_log.message_count, 2)
        self.assertEqual(tutor_log.tokens_used, 100)

        # Verify UserAnalytics tutor counts
        analytics = UserAnalytics.objects.get(user=self.user)
        self.assertEqual(analytics.tutor_sessions, 1)
        self.assertEqual(analytics.tutor_messages, 1)

    def test_dashboard_analytics_endpoint(self) -> None:
        # Seed an activity
        DailyActivity.objects.create(
            user=self.user,
            date=datetime.date.today(),
            queries_executed=5,
            levels_completed=1,
            xp_earned=50
        )

        response = self.client.get("/api/v1/analytics/dashboard/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertIn("summary", response.data["data"])
        self.assertIn("kpis", response.data["data"])
        self.assertIn("activity_timeline", response.data["data"])

    def test_personal_statistics_endpoint(self) -> None:
        response = self.client.get("/api/v1/analytics/personal/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertIn("personal", response.data["data"])
        self.assertIn("community_averages", response.data["data"])

    def test_learning_insights_endpoint(self) -> None:
        response = self.client.get("/api/v1/analytics/learning/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertIn("metrics", response.data["data"])
        self.assertIn("insights", response.data["data"])

    def test_tutor_insights_endpoint(self) -> None:
        response = self.client.get("/api/v1/analytics/tutor/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertIn("metrics", response.data["data"])
        self.assertIn("focus_areas", response.data["data"])

    def test_challenge_insights_endpoint(self) -> None:
        response = self.client.get("/api/v1/analytics/challenges/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertIn("metrics", response.data["data"])
        self.assertIn("status", response.data["data"])

    def test_activity_timeline_pagination(self) -> None:
        # Seed daily activities
        DailyActivity.objects.create(
            user=self.user,
            date=datetime.date.today(),
            queries_executed=2,
            levels_completed=0
        )
        DailyActivity.objects.create(
            user=self.user,
            date=datetime.date.today() - datetime.timedelta(days=1),
            queries_executed=5,
            levels_completed=1
        )

        response = self.client.get("/api/v1/analytics/timeline/?limit=1")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(response.data["data"]["count"], 2)
        self.assertEqual(len(response.data["data"]["results"]), 1)

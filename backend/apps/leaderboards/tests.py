from datetime import date, timedelta
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.levels.models import Arc, Phase, Level, DifficultyChoices
from apps.progress.models import LevelCompletion
from apps.gamification.models import XPTransaction, UserStreak, UserWallet, XPTransactionType
from apps.gamification.services import GamificationService
from apps.achievements.models import Achievement, UserAchievement, TriggerType
from apps.leaderboards.models import LeaderboardType, UserRanking, LeaderboardSnapshot, RankingHistory
from apps.leaderboards.services import LeaderboardService, MockRedis

User = get_user_model()


class LeaderboardTests(APITestCase):
    """Integrates tests verifying Redis Sorted Sets, signal bindings, ranks queries, and materialized snapshots."""

    def setUp(self) -> None:
        self.global_url = reverse("leaderboards:global_leaderboard")
        self.weekly_url = reverse("leaderboards:weekly_leaderboard")
        self.monthly_url = reverse("leaderboards:monthly_leaderboard")
        self.rank_url = reverse("leaderboards:user_rank")
        self.history_url = reverse("leaderboards:ranking_history")

        # 1. Create a minimal levels layout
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

        # 2. Create users
        self.user1 = User.objects.create_user(
            username="sql_master",
            email="master@sqlmentor.dev",
            password="SecurePassword123!"
        )
        self.user2 = User.objects.create_user(
            username="sql_rookie",
            email="rookie@sqlmentor.dev",
            password="SecurePassword123!"
        )

        self.wallet1 = GamificationService.get_or_create_wallet(self.user1)
        self.wallet2 = GamificationService.get_or_create_wallet(self.user2)

        # Force mock redis client in test environment
        LeaderboardService._redis_client = MockRedis()

        # 3. Authenticate user1
        from rest_framework_simplejwt.tokens import RefreshToken
        jwt_token = RefreshToken.for_user(self.user1)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jwt_token.access_token}")

    def test_xp_transaction_signals_and_redis_scores(self) -> None:
        """Verifies that XPTransactions update global, weekly, and monthly sorted sets in Redis."""
        # Log XP transactions via service to trigger post_save signals
        GamificationService.award_xp(self.user1, 150, XPTransactionType.LEVEL_COMPLETE)
        GamificationService.award_xp(self.user2, 80, XPTransactionType.LEVEL_COMPLETE)

        client = LeaderboardService.get_redis_client()
        today = timezone.localdate()

        # Verify global XP sorted set
        global_key = LeaderboardService._get_redis_key(LeaderboardType.GLOBAL_XP, today)
        self.assertEqual(client.zscore(global_key, str(self.user1.id)), 150.0)
        self.assertEqual(client.zscore(global_key, str(self.user2.id)), 80.0)
        self.assertEqual(client.zrevrank(global_key, str(self.user1.id)), 0)  # Rank 1 (0-indexed)
        self.assertEqual(client.zrevrank(global_key, str(self.user2.id)), 1)  # Rank 2 (0-indexed)

        # Verify weekly XP sorted set
        weekly_key = LeaderboardService._get_redis_key(LeaderboardType.WEEKLY_XP, today)
        self.assertEqual(client.zscore(weekly_key, str(self.user1.id)), 150.0)
        self.assertEqual(client.zscore(weekly_key, str(self.user2.id)), 80.0)

    def test_level_completions_achievement_and_streak_signals(self) -> None:
        """Verifies level completions, achievements, and streaks trigger signals updating Redis."""
        # 1. Level Completion signal
        LevelCompletion.objects.create(
            user=self.user1,
            level=self.level_1,
            is_completed=True,
            completed_without_hints=True
        )
        client = LeaderboardService.get_redis_client()
        today = timezone.localdate()
        level_key = LeaderboardService._get_redis_key(LeaderboardType.LEVEL, today)
        self.assertEqual(client.zscore(level_key, str(self.user1.id)), 1.0)

        # 2. Achievement signal
        achievement = Achievement.objects.create(
            slug="sql-hero",
            name="SQL Hero",
            description="",
            icon_name="",
            trigger_type=TriggerType.XP_MILESTONE,
            trigger_threshold=100
        )
        UserAchievement.objects.create(
            user=self.user1,
            achievement=achievement,
            xp_awarded=0,
            coin_awarded=0
        )
        ach_key = LeaderboardService._get_redis_key(LeaderboardType.ACHIEVEMENT, today)
        self.assertEqual(client.zscore(ach_key, str(self.user1.id)), 1.0)

        # 3. Streak signal
        streak = GamificationService.get_or_create_streak(self.user1)
        streak.current_streak = 5
        streak.save()  # Triggers post_save
        streak_key = LeaderboardService._get_redis_key(LeaderboardType.STREAK, today)
        self.assertEqual(client.zscore(streak_key, str(self.user1.id)), 5.0)

    def test_top_players_endpoints_and_postgres_fallback(self) -> None:
        """Verifies retrieving top players list, testing both Redis hit and Postgres fallback layouts."""
        # Seed scores
        LeaderboardService.update_user_score(str(self.user1.id), LeaderboardType.GLOBAL_XP, 200)
        LeaderboardService.update_user_score(str(self.user2.id), LeaderboardType.GLOBAL_XP, 100)

        # Test GET Global Leaderboard
        response = self.client.get(self.global_url, {"metric": "xp"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["data"]), 2)
        self.assertEqual(response.data["data"][0]["username"], "sql_master")
        self.assertEqual(response.data["data"][0]["score"], 200)
        self.assertEqual(response.data["data"][1]["username"], "sql_rookie")
        self.assertEqual(response.data["data"][1]["score"], 100)

        # Force clear Redis to test fallback consistency
        LeaderboardService._redis_client = MockRedis()
        
        # Populate PostgreSQL rankings
        UserRanking.objects.create(user=self.user1, leaderboard_type=LeaderboardType.GLOBAL_XP, score=200, rank=1)
        UserRanking.objects.create(user=self.user2, leaderboard_type=LeaderboardType.GLOBAL_XP, score=100, rank=2)

        # Re-query
        response2 = self.client.get(self.global_url, {"metric": "xp"})
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response2.data["data"]), 2)
        self.assertEqual(response2.data["data"][0]["username"], "sql_master")

    def test_user_rank_endpoint(self) -> None:
        """Verifies endpoint retrieving rank and score values for the logged user."""
        LeaderboardService.update_user_score(str(self.user1.id), LeaderboardType.GLOBAL_XP, 300)
        LeaderboardService.update_user_score(str(self.user2.id), LeaderboardType.GLOBAL_XP, 500)

        response = self.client.get(self.rank_url, {"leaderboard_type": "global_xp"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["rank"], 2)  # User 1 has 300 XP, User 2 has 500 XP (rank 1)
        self.assertEqual(response.data["data"]["score"], 300)

    def test_snapshot_materialization_and_history_tracking(self) -> None:
        """Verifies daily snapshot generation freezes ranks and populates historical logs."""
        today = timezone.localdate()

        # Seed scores
        LeaderboardService.update_user_score(str(self.user1.id), LeaderboardType.GLOBAL_XP, 1000, today)
        LeaderboardService.update_user_score(str(self.user2.id), LeaderboardType.GLOBAL_XP, 500, today)

        # Generate snapshot
        snapshot = LeaderboardService.generate_leaderboard_snapshot(LeaderboardType.GLOBAL_XP, today)
        self.assertIsNotNone(snapshot)
        self.assertEqual(snapshot.date, today)
        self.assertEqual(snapshot.snapshot_data[0]["username"], "sql_master")

        # Verify UserRanking and RankingHistory populated
        ranking = UserRanking.objects.get(user=self.user1, leaderboard_type=LeaderboardType.GLOBAL_XP)
        self.assertEqual(ranking.rank, 1)
        self.assertEqual(ranking.score, 1000)

        history = RankingHistory.objects.filter(user=self.user1, leaderboard_type=LeaderboardType.GLOBAL_XP).first()
        self.assertIsNotNone(history)
        self.assertEqual(history.date, today)
        self.assertEqual(history.rank, 1)
        self.assertEqual(history.score, 1000)

        # Query history endpoint
        response = self.client.get(self.history_url, {"leaderboard_type": "global_xp"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["data"]), 1)
        self.assertEqual(response.data["data"][0]["rank"], 1)

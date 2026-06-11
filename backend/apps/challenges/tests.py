from datetime import date, timedelta
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.levels.models import Arc, Phase, Level, DifficultyChoices
from apps.progress.models import LevelCompletion, LevelAttempt
from apps.gamification.models import UserWallet, XPTransaction, CoinTransaction, XPTransactionType, CoinTransactionType
from apps.gamification.services import GamificationService
from apps.challenges.models import DailyChallenge, UserChallengeProgress, ChallengeCompletion, ChallengeType
from apps.challenges.services import ChallengeService

User = get_user_model()


class DailyChallengeTests(APITestCase):
    """Integrates tests verifying daily challenge generation, progression, rewards, rotation, and streaks."""

    def setUp(self) -> None:
        self.today_url = reverse("challenges:today_challenge")
        self.progress_url = reverse("challenges:challenge_progress")
        self.history_url = reverse("challenges:challenge_history")

        # 1. Create a campaign structure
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
            xp_reward=50, coin_reward=10, order_index=1, is_published=True,
            is_daily_challenge_eligible=True, is_boss_level=False
        )
        self.boss_level = Level.objects.create(
            id=2, arc=self.arc, phase=self.phase, title="Boss Level", slug="boss-level",
            story_scenario="", question_text="", learning_objective="",
            difficulty=DifficultyChoices.INTERMEDIATE, difficulty_label="",
            xp_reward=100, coin_reward=30, order_index=2, is_published=True,
            is_daily_challenge_eligible=True, is_boss_level=True
        )

        # 2. Create User
        self.user = User.objects.create_user(
            username="sql_challenger",
            email="challenger@sqlmentor.dev",
            password="SecurePassword123!"
        )
        
        # 3. Create wallet
        self.wallet = GamificationService.get_or_create_wallet(self.user)

        # 4. Authenticate
        from rest_framework_simplejwt.tokens import RefreshToken
        jwt_token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jwt_token.access_token}")

    def test_daily_challenge_generation_and_rotation(self) -> None:
        """Verifies that challenges are generated correctly and rotated daily."""
        today = timezone.localdate()
        challenge_1 = ChallengeService.get_or_create_daily_challenge(today)
        self.assertIsNotNone(challenge_1)
        self.assertEqual(challenge_1.date, today)

        # Generating on the same day must yield the same challenge
        challenge_2 = ChallengeService.get_or_create_daily_challenge(today)
        self.assertEqual(challenge_1.id, challenge_2.id)

        # Generating on a different day must rotate the challenge
        tomorrow = today + timedelta(days=1)
        challenge_tomorrow = ChallengeService.get_or_create_daily_challenge(tomorrow)
        self.assertNotEqual(challenge_1.id, challenge_tomorrow.id)
        self.assertEqual(challenge_tomorrow.date, tomorrow)

    def test_endpoint_get_today_challenge(self) -> None:
        """Verifies retrieving today's challenge metadata through API."""
        response = self.client.get(self.today_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertIn("title", response.data["data"])
        self.assertIn("challenge_type", response.data["data"])

    def test_complete_level_challenge_flow(self) -> None:
        """Verifies progress and completion updates for a Level completion objective."""
        today = timezone.localdate()
        
        # Force create a specific COMPLETE_LEVEL challenge
        challenge = DailyChallenge.objects.create(
            date=today,
            challenge_type=ChallengeType.COMPLETE_LEVEL,
            target_level=self.level_1,
            target_value=1,
            xp_reward=100,
            coin_reward=40,
            title="Complete Level 1",
            description="Complete the level today."
        )

        # Verify initial progress is 0
        progress = ChallengeService.get_challenge_progress(self.user, today)
        self.assertEqual(progress.current_value, 0)
        self.assertFalse(progress.is_completed)

        # Trigger completion of level 1
        LevelCompletion.objects.create(
            user=self.user,
            level=self.level_1,
            is_completed=True,
            completed_without_hints=True
        )

        # Verify progress increments and completes challenge
        progress.refresh_from_db()
        self.assertEqual(progress.current_value, 1)
        self.assertTrue(progress.is_completed)

        # Verify completion log is created
        completion = ChallengeCompletion.objects.filter(user=self.user, daily_challenge=challenge).first()
        self.assertIsNotNone(completion)
        self.assertEqual(completion.streak_count, 1)

        # Verify rewards are awarded to wallet
        self.wallet.refresh_from_db()
        self.assertEqual(self.wallet.xp_balance, 100)
        self.assertEqual(self.wallet.coin_balance, 40)

    def test_no_hints_challenge_flow(self) -> None:
        """Verifies that hint usages invalidate complete_level objectives under hint-free conditions."""
        today = timezone.localdate()
        challenge = DailyChallenge.objects.create(
            date=today,
            challenge_type=ChallengeType.USE_NO_HINTS,
            target_level=self.level_1,
            target_value=1,
            xp_reward=50,
            coin_reward=20,
            title="Use No Hints",
            description="Complete level 1 without using hints."
        )

        # Complete level 1 but WITH hints (completed_without_hints=False)
        LevelCompletion.objects.create(
            user=self.user,
            level=self.level_1,
            is_completed=True,
            completed_without_hints=False
        )

        # Progress should remain 0
        progress = ChallengeService.get_challenge_progress(self.user, today)
        self.assertEqual(progress.current_value, 0)
        self.assertFalse(progress.is_completed)

    def test_complete_level_first_try_flow(self) -> None:
        """Verifies first-try solve updates for a challenge."""
        today = timezone.localdate()
        challenge = DailyChallenge.objects.create(
            date=today,
            challenge_type=ChallengeType.COMPLETE_FIRST_TRY,
            target_level=self.level_1,
            target_value=1,
            xp_reward=50,
            coin_reward=20,
            title="First Try",
            description="Complete level 1 on your first attempt."
        )

        # Log an incorrect attempt first
        LevelAttempt.objects.create(
            user=self.user,
            level=self.level_1,
            sql_query="SELECT * FROM users;",
            is_correct=False
        )
        # Log a correct attempt second
        LevelAttempt.objects.create(
            user=self.user,
            level=self.level_1,
            sql_query="SELECT * FROM users;",
            is_correct=True
        )
        # Complete level
        LevelCompletion.objects.create(
            user=self.user,
            level=self.level_1,
            is_completed=True,
            completed_without_hints=True
        )

        # Since attempts > 1, challenge is not complete
        progress = ChallengeService.get_challenge_progress(self.user, today)
        self.assertEqual(progress.current_value, 0)
        self.assertFalse(progress.is_completed)

    def test_earn_xp_and_coin_target_challenges(self) -> None:
        """Verifies progress updates triggered by XP and Coin accumulation ledger entries."""
        today = timezone.localdate()
        
        # 1. Test XP target challenge
        challenge_xp = DailyChallenge.objects.create(
            date=today,
            challenge_type=ChallengeType.EARN_XP_TARGET,
            target_value=100,
            xp_reward=50,
            coin_reward=20,
            title="Earn 100 XP",
            description="Earn 100 XP from any activities."
        )

        # Award 40 XP
        GamificationService.award_xp(self.user, 40, XPTransactionType.LEVEL_COMPLETE)
        progress_xp = ChallengeService.get_challenge_progress(self.user, today)
        self.assertEqual(progress_xp.current_value, 40)
        self.assertFalse(progress_xp.is_completed)

        # Award another 70 XP (Total 110 XP, target is 100)
        GamificationService.award_xp(self.user, 70, XPTransactionType.LEVEL_COMPLETE)
        progress_xp.refresh_from_db()
        self.assertEqual(progress_xp.current_value, 110)
        self.assertTrue(progress_xp.is_completed)

        # 2. Test Coin target challenge
        tomorrow = today + timedelta(days=1)
        challenge_coin = DailyChallenge.objects.create(
            date=tomorrow,
            challenge_type=ChallengeType.EARN_COIN_TARGET,
            target_value=20,
            xp_reward=50,
            coin_reward=20,
            title="Earn 20 Coins",
            description="Earn 20 coins today."
        )

        # Award 25 coins on tomorrow's date
        # Note: We must fetch challenge progress for tomorrow to initialize it
        progress_coin = ChallengeService.get_challenge_progress(self.user, tomorrow)
        
        # Mock timezone to tomorrow for signal processing
        original_localdate = timezone.localdate
        timezone.localdate = lambda: tomorrow
        try:
            GamificationService.award_coins(self.user, 25, CoinTransactionType.LEVEL_COMPLETE)
            progress_coin.refresh_from_db()
            self.assertEqual(progress_coin.current_value, 25)
            self.assertTrue(progress_coin.is_completed)
        finally:
            timezone.localdate = original_localdate

    def test_challenge_streak_support_and_history(self) -> None:
        """Verifies consecutive completion streak tracking and challenge history endpoints."""
        today = timezone.localdate()
        yesterday = today - timedelta(days=1)

        # Create challenge yesterday and today
        challenge_yes = DailyChallenge.objects.create(
            date=yesterday,
            challenge_type=ChallengeType.COMPLETE_LEVEL,
            target_level=self.level_1,
            target_value=1,
            xp_reward=50,
            coin_reward=20,
            title="Yesterday Challenge",
            description=""
        )

        challenge_today = DailyChallenge.objects.create(
            date=today,
            challenge_type=ChallengeType.COMPLETE_LEVEL,
            target_level=self.level_1,
            target_value=1,
            xp_reward=50,
            coin_reward=20,
            title="Today Challenge",
            description=""
        )

        # 1. Complete yesterday's challenge
        ChallengeService.update_challenge_progress(self.user, challenge_yes, 1)
        comp_yes = ChallengeCompletion.objects.get(user=self.user, daily_challenge=challenge_yes)
        self.assertEqual(comp_yes.streak_count, 1)

        # 2. Complete today's challenge
        ChallengeService.update_challenge_progress(self.user, challenge_today, 1)
        comp_today = ChallengeCompletion.objects.get(user=self.user, daily_challenge=challenge_today)
        self.assertEqual(comp_today.streak_count, 2)

        # 3. Verify history endpoint returning list of completions
        response = self.client.get(self.history_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["data"]), 2)
        self.assertEqual(response.data["data"][0]["streak_count"], 2)
        self.assertEqual(response.data["data"][1]["streak_count"], 1)

from datetime import date, timedelta
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.gamification.models import (
    XPTransaction,
    CoinTransaction,
    UserWallet,
    UserStreak,
    RewardClaim,
    XPTransactionType,
    CoinTransactionType,
    RewardType
)
from apps.gamification.services import GamificationService

User = get_user_model()


class GamificationTests(APITestCase):
    """Integrates tests checking wallet balance ledgers, daily streak freezes, and reward claim transactions."""

    def setUp(self) -> None:
        self.wallet_url = reverse("gamification:wallet_detail")
        self.xp_url = reverse("gamification:xp_history")
        self.coins_url = reverse("gamification:coins_history")
        self.streak_url = reverse("gamification:streak_detail")
        self.claim_url = reverse("gamification:reward_claim")

        self.user = User.objects.create_user(
            username="gamer_student",
            email="gamer@sqlmentor.dev",
            password="SecurePassword123!"
        )

        from rest_framework_simplejwt.tokens import RefreshToken
        jwt_token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jwt_token.access_token}")

    def test_wallet_auto_creation_signal(self) -> None:
        wallet = UserWallet.objects.filter(user=self.user).first()
        self.assertIsNotNone(wallet)
        self.assertEqual(wallet.xp_balance, 0)
        self.assertEqual(wallet.coin_balance, 0)

    def test_award_xp_service(self) -> None:
        tx = GamificationService.award_xp(
            user=self.user,
            amount=500,
            transaction_type=XPTransactionType.LEVEL_COMPLETE,
            description="Completed level"
        )
        self.assertEqual(tx.balance_after, 500)
        
        # Verify wallet cache sync
        wallet = UserWallet.objects.get(user=self.user)
        self.assertEqual(wallet.xp_balance, 500)
        self.assertEqual(wallet.platform_level, 1)

        # Platform level boundary check (1000 XP per level)
        GamificationService.award_xp(
            user=self.user,
            amount=1500,
            transaction_type=XPTransactionType.ADMIN_GRANT
        )
        wallet.refresh_from_db()
        self.assertEqual(wallet.xp_balance, 2000)
        self.assertEqual(wallet.platform_level, 3)

    def test_award_and_deduct_coins(self) -> None:
        # 1. Award
        GamificationService.award_coins(
            user=self.user,
            amount=100,
            transaction_type=CoinTransactionType.LEVEL_COMPLETE
        )
        wallet = UserWallet.objects.get(user=self.user)
        self.assertEqual(wallet.coin_balance, 100)

        # 2. Deduct
        GamificationService.deduct_coins(
            user=self.user,
            amount=40,
            transaction_type=CoinTransactionType.SPEND_HINT
        )
        wallet.refresh_from_db()
        self.assertEqual(wallet.coin_balance, 60)

        # 3. Insufficient balance test
        with self.assertRaises(Exception):
            GamificationService.deduct_coins(
                user=self.user,
                amount=100,
                transaction_type=CoinTransactionType.SPEND_HINT
            )

    def test_streak_increment_consecutive_days(self) -> None:
        streak = UserStreak.objects.get(user=self.user)
        self.assertEqual(streak.current_streak, 0)

        # 1. Day 1: Activity
        GamificationService.update_streak(self.user)
        streak.refresh_from_db()
        self.assertEqual(streak.current_streak, 1)
        self.assertEqual(streak.last_activity_date, date.today())

        # 2. Set activity to yesterday to simulate consecutive day progression
        streak.last_activity_date = date.today() - timedelta(days=1)
        streak.save()

        # 3. Day 2: Activity
        GamificationService.update_streak(self.user)
        streak.refresh_from_db()
        self.assertEqual(streak.current_streak, 2)
        self.assertEqual(streak.longest_streak, 2)

    def test_streak_freeze_consumption_on_activity_gap(self) -> None:
        streak = UserStreak.objects.get(user=self.user)
        streak.current_streak = 5
        streak.longest_streak = 5
        # Set last activity to 3 days ago (gap in streak)
        streak.last_activity_date = date.today() - timedelta(days=3)
        streak.freeze_count = 1  # 1 freeze token available
        streak.save()

        # Update streak should consume freeze instead of resetting to 0
        GamificationService.update_streak(self.user)
        streak.refresh_from_db()
        
        # Freeze used today is marked. Current streak returns to 1 since we had a multi-day gap
        # but if it was exactly 2 days ago, the streak is saved. Let's inspect freeze count.
        self.assertEqual(streak.freeze_count, 0)
        self.assertTrue(streak.freeze_used_today)

    def test_reward_claim_and_wallet_derivation(self) -> None:
        # 1. Earn coins
        GamificationService.award_coins(self.user, 150, CoinTransactionType.ADMIN_GRANT)

        # 2. POST claim freeze token cost=100 coins
        claim_data = {
            "reward_type": RewardType.STREAK_FREEZE,
            "coin_cost": 100,
            "metadata": {}
        }
        response = self.client.post(self.claim_url, claim_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify coins deducted and freeze token added
        wallet = UserWallet.objects.get(user=self.user)
        self.assertEqual(wallet.coin_balance, 50)

        streak = UserStreak.objects.get(user=self.user)
        self.assertEqual(streak.freeze_count, 1)

        # 3. Source of Truth verification: corrupt wallet balance cache
        wallet.coin_balance = 9999
        wallet.save()

        # Recalculate balances from transactions should restore correct sum (150 - 100 = 50)
        synced_wallet = GamificationService.recalculate_balances_from_logs(self.user)
        self.assertEqual(synced_wallet.coin_balance, 50)

import uuid
from datetime import date, timedelta
from typing import Dict, Any, Tuple, Optional
from django.db import transaction
from django.db.models import Sum
from django.core.exceptions import ValidationError
from rest_framework.exceptions import APIException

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

# Typings import helper
from django.contrib.auth import get_user_model
User = get_user_model()


class InsufficientFundsException(APIException):
    status_code = 400
    default_detail = "Insufficient coin balance for this operation."
    default_code = "ERR_INSUFFICIENT_FUNDS"


class GamificationService:
    """Service layer managing ledger audits, wallets syncs, streaks, and reward purchases."""

    @staticmethod
    def calculate_platform_level(xp: int) -> int:
        """Calculates platform rank (1-100) based on cumulative XP (1000 XP per level)."""
        return min(max((xp // 1000) + 1, 1), 100)

    @classmethod
    def get_or_create_wallet(cls, user: User) -> UserWallet:
        wallet, _ = UserWallet.objects.get_or_create(user=user)
        return wallet

    @classmethod
    def get_or_create_streak(cls, user: User) -> UserStreak:
        streak, _ = UserStreak.objects.get_or_create(user=user)
        return streak

    @classmethod
    @transaction.atomic
    def recalculate_balances_from_logs(cls, user: User) -> UserWallet:
        """Source of Truth synchronization: recreates balance cache from raw transaction files."""
        wallet = cls.get_or_create_wallet(user)
        
        # Lock wallet
        wallet = UserWallet.objects.select_for_update().get(id=wallet.id)

        xp_sum = XPTransaction.objects.filter(user=user).aggregate(total=Sum("amount"))["total"] or 0
        coin_sum = CoinTransaction.objects.filter(user=user).aggregate(total=Sum("amount"))["total"] or 0

        wallet.xp_balance = max(xp_sum, 0)
        wallet.coin_balance = max(coin_sum, 0)
        wallet.platform_level = cls.calculate_platform_level(wallet.xp_balance)
        wallet.save()

        return wallet

    @classmethod
    @transaction.atomic
    def award_xp(
        cls, user: User, amount: int, transaction_type: str, reference_id: Optional[uuid.UUID] = None, description: Optional[str] = None
    ) -> XPTransaction:
        """Atomically logs XP increases/reductions and updates wallet cache."""
        wallet = cls.get_or_create_wallet(user)
        wallet = UserWallet.objects.select_for_update().get(id=wallet.id)

        new_balance = max(wallet.xp_balance + amount, 0)
        
        tx = XPTransaction.objects.create(
            user=user,
            amount=amount,
            transaction_type=transaction_type,
            reference_id=reference_id,
            balance_after=new_balance,
            description=description
        )

        wallet.xp_balance = new_balance
        wallet.platform_level = cls.calculate_platform_level(new_balance)
        wallet.save()

        return tx

    @classmethod
    @transaction.atomic
    def award_coins(
        cls, user: User, amount: int, transaction_type: str, reference_id: Optional[uuid.UUID] = None, description: Optional[str] = None
    ) -> CoinTransaction:
        """Atomically awards coins and updates wallet cache."""
        wallet = cls.get_or_create_wallet(user)
        wallet = UserWallet.objects.select_for_update().get(id=wallet.id)

        new_balance = max(wallet.coin_balance + amount, 0)

        tx = CoinTransaction.objects.create(
            user=user,
            amount=amount,
            transaction_type=transaction_type,
            reference_id=reference_id,
            balance_after=new_balance,
            description=description
        )

        wallet.coin_balance = new_balance
        wallet.save()

        return tx

    @classmethod
    @transaction.atomic
    def deduct_coins(
        cls, user: User, amount: int, transaction_type: str, reference_id: Optional[uuid.UUID] = None, description: Optional[str] = None
    ) -> CoinTransaction:
        """Deducts coins after verifying sufficient balance in transaction logs."""
        wallet = cls.get_or_create_wallet(user)
        wallet = UserWallet.objects.select_for_update().get(id=wallet.id)

        if wallet.coin_balance < amount:
            raise InsufficientFundsException()

        new_balance = wallet.coin_balance - amount

        tx = CoinTransaction.objects.create(
            user=user,
            amount=-amount,
            transaction_type=transaction_type,
            reference_id=reference_id,
            balance_after=new_balance,
            description=description
        )

        wallet.coin_balance = new_balance
        wallet.save()

        return tx

    @classmethod
    @transaction.atomic
    def update_streak(cls, user: User) -> UserStreak:
        """Main daily activity streak checker logic."""
        streak = cls.get_or_create_streak(user)
        streak = UserStreak.objects.select_for_update().get(id=streak.id)

        today = date.today()
        yesterday = today - timedelta(days=1)

        if streak.last_activity_date == today:
            # Already logged today
            return streak

        if streak.last_activity_date == yesterday:
            # Consecutive day
            streak.current_streak += 1
            if streak.current_streak > streak.longest_streak:
                streak.longest_streak = streak.current_streak
            streak.last_activity_date = today
        elif streak.last_activity_date is None:
            # First activity ever
            streak.current_streak = 1
            streak.longest_streak = max(streak.longest_streak, 1)
            streak.streak_start_date = today
            streak.last_activity_date = today
        else:
            # Gap in activity - check freeze
            if streak.freeze_count > 0 and not streak.freeze_used_today:
                # Consume freeze
                streak.freeze_count -= 1
                streak.freeze_used_today = True
                # Keep active, set activity date to yesterday so today's completion increments it
                streak.last_activity_date = yesterday
                return cls.update_streak(user)
            else:
                # Broken streak
                streak.current_streak = 1
                streak.streak_start_date = today
                streak.last_activity_date = today
                streak.freeze_used_today = False

        streak.save()
        return streak

    @classmethod
    @transaction.atomic
    def claim_reward(cls, user: User, reward_type: str, coin_cost: int, metadata: Optional[Dict[str, Any]] = None) -> RewardClaim:
        """Deducts coins and logs claimed freeze tokens or cosmetics."""
        # 1. Deduct cost
        cls.deduct_coins(
            user=user,
            amount=coin_cost,
            transaction_type=CoinTransactionType.SPEND_FREEZE if reward_type == RewardType.STREAK_FREEZE else CoinTransactionType.ADMIN_DEDUCT,
            description=f"Purchased reward: {reward_type}"
        )

        # 2. Grant rewards adjustments
        if reward_type == RewardType.STREAK_FREEZE:
            streak = cls.get_or_create_streak(user)
            streak = UserStreak.objects.select_for_update().get(id=streak.id)
            streak.freeze_count += 1
            streak.save()

        claim = RewardClaim.objects.create(
            user=user,
            reward_type=reward_type,
            coin_cost=coin_cost,
            claim_metadata=metadata
        )

        return claim

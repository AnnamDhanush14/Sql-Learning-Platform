from rest_framework import serializers
from apps.gamification.models import (
    XPTransaction,
    CoinTransaction,
    UserWallet,
    UserStreak,
    RewardClaim,
    RewardType
)


class UserWalletSerializer(serializers.ModelSerializer):
    """Serializes user wallet balance caches."""
    class Meta:
        model = UserWallet
        fields = ["xp_balance", "coin_balance", "platform_level"]
        read_only_fields = fields


class XPTransactionSerializer(serializers.ModelSerializer):
    """Serializes XP ledger transaction history logs."""
    class Meta:
        model = XPTransaction
        fields = [
            "id", "amount", "transaction_type", "reference_id",
            "balance_after", "description", "created_at"
        ]
        read_only_fields = fields


class CoinTransactionSerializer(serializers.ModelSerializer):
    """Serializes Coin ledger transaction history logs."""
    class Meta:
        model = CoinTransaction
        fields = [
            "id", "amount", "transaction_type", "reference_id",
            "balance_after", "description", "created_at"
        ]
        read_only_fields = fields


class UserStreakSerializer(serializers.ModelSerializer):
    """Serializes active streak parameters."""
    class Meta:
        model = UserStreak
        fields = [
            "current_streak", "longest_streak", "last_activity_date",
            "streak_start_date", "freeze_count", "freeze_used_today"
        ]
        read_only_fields = fields


class RewardClaimSerializer(serializers.ModelSerializer):
    """Serializes claimed items log entries."""
    class Meta:
        model = RewardClaim
        fields = ["id", "reward_type", "coin_cost", "claim_metadata", "claimed_at"]
        read_only_fields = fields


class ClaimRewardRequestSerializer(serializers.Serializer):
    """Validates incoming requests to purchase freeze tokens or profile themes."""
    reward_type = serializers.ChoiceField(choices=RewardType.choices)
    coin_cost = serializers.IntegerField(min_value=0)
    metadata = serializers.JSONField(required=False, default=dict)

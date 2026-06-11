from rest_framework import serializers
from apps.leaderboards.models import UserRanking, LeaderboardSnapshot, RankingHistory


class LeaderboardRowSerializer(serializers.Serializer):
    """Serializes a single rank row in the leaderboard response listings."""
    rank = serializers.IntegerField(read_only=True)
    user_id = serializers.UUIDField(read_only=True)
    username = serializers.CharField(read_only=True)
    avatar_url = serializers.URLField(read_only=True, allow_null=True)
    score = serializers.IntegerField(read_only=True)


class UserRankingSerializer(serializers.ModelSerializer):
    """Serializes a user's specific leaderboard rank score mapping details."""
    username = serializers.CharField(source="user.username", read_only=True)
    avatar_url = serializers.URLField(source="user.avatar_url", read_only=True)

    class Meta:
        model = UserRanking
        fields = ["id", "username", "avatar_url", "leaderboard_type", "score", "rank", "updated_at"]
        read_only_fields = fields


class LeaderboardSnapshotSerializer(serializers.ModelSerializer):
    """Serializes materialized leaderboard historical snapshots."""
    class Meta:
        model = LeaderboardSnapshot
        fields = ["id", "date", "leaderboard_type", "snapshot_data", "created_at"]
        read_only_fields = fields


class RankingHistorySerializer(serializers.ModelSerializer):
    """Serializes a user's rank changes timeline log over dates."""
    class Meta:
        model = RankingHistory
        fields = ["id", "leaderboard_type", "date", "score", "rank", "created_at"]
        read_only_fields = fields

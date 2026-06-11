import uuid
from django.db import models
from django.conf import settings


class LeaderboardType(models.TextChoices):
    """Enumeration of active leaderboard metrics and intervals."""
    GLOBAL_XP = "global_xp", "Global XP"
    WEEKLY_XP = "weekly_xp", "Weekly XP"
    MONTHLY_XP = "monthly_xp", "Monthly XP"
    LEVEL = "level", "Levels Completed"
    STREAK = "streak", "Streak Days"
    ACHIEVEMENT = "achievement", "Achievements Unlocked"


class UserRanking(models.Model):
    """Materialized cache representation of current user ranks and scores in PostgreSQL."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="rankings"
    )
    leaderboard_type = models.CharField(
        max_length=30,
        choices=LeaderboardType.choices
    )
    score = models.IntegerField(default=0)
    rank = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "leaderboards_userranking"
        unique_together = [("user", "leaderboard_type")]
        indexes = [
            models.Index(fields=["leaderboard_type", "rank"]),
            models.Index(fields=["leaderboard_type", "score"]),
        ]

    def __str__(self) -> str:
        return f"{self.user.username} - {self.leaderboard_type}: Rank {self.rank} ({self.score})"


class LeaderboardSnapshot(models.Model):
    """Frozen daily, weekly, or monthly snapshots representing the top 100 players list."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField(db_index=True)
    leaderboard_type = models.CharField(
        max_length=30,
        choices=LeaderboardType.choices
    )
    snapshot_data = models.JSONField(help_text="Ordered list of top 100 ranks: [{rank, user_id, username, score}]")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "leaderboards_leaderboardsnapshot"
        unique_together = [("date", "leaderboard_type")]

    def __str__(self) -> str:
        return f"{self.leaderboard_type} Snapshot - {self.date}"


class RankingHistory(models.Model):
    """Historical timeline log tracking specific user ranks over time for graphical dashboards."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ranking_history"
    )
    leaderboard_type = models.CharField(
        max_length=30,
        choices=LeaderboardType.choices
    )
    date = models.DateField(db_index=True)
    score = models.IntegerField()
    rank = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "leaderboards_rankinghistory"
        unique_together = [("user", "leaderboard_type", "date")]

    def __str__(self) -> str:
        return f"{self.user.username} - {self.leaderboard_type} on {self.date}: Rank {self.rank}"

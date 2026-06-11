from django.contrib import admin
from apps.leaderboards.models import UserRanking, LeaderboardSnapshot, RankingHistory


class UserRankingAdmin(admin.ModelAdmin):
    """Admin display representing current materialized user ranking registers."""
    list_display = ("user", "leaderboard_type", "score", "rank", "updated_at")
    list_filter = ("leaderboard_type", "updated_at")
    search_fields = ("user__username", "user__email")
    ordering = ("leaderboard_type", "rank")


class LeaderboardSnapshotAdmin(admin.ModelAdmin):
    """Admin configuration displaying frozen top-100 snapshots list."""
    list_display = ("date", "leaderboard_type", "created_at")
    list_filter = ("leaderboard_type", "date")
    readonly_fields = ("date", "leaderboard_type", "snapshot_data", "created_at")

    def has_add_permission(self, request, obj=None) -> bool:
        return False


class RankingHistoryAdmin(admin.ModelAdmin):
    """Admin log representing user ranking changes trajectory logs."""
    list_display = ("user", "leaderboard_type", "date", "score", "rank", "created_at")
    list_filter = ("leaderboard_type", "date")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("user", "leaderboard_type", "date", "score", "rank", "created_at")

    def has_add_permission(self, request, obj=None) -> bool:
        return False


admin.site.register(UserRanking, UserRankingAdmin)
admin.site.register(LeaderboardSnapshot, LeaderboardSnapshotAdmin)
admin.site.register(RankingHistory, RankingHistoryAdmin)

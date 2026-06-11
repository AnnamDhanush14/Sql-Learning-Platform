from django.urls import path
from apps.leaderboards.views import (
    GlobalLeaderboardView,
    WeeklyLeaderboardView,
    MonthlyLeaderboardView,
    UserRankView,
    RankingHistoryView
)

app_name = "leaderboards"

urlpatterns = [
    path("global/", GlobalLeaderboardView.as_view(), name="global_leaderboard"),
    path("weekly/", WeeklyLeaderboardView.as_view(), name="weekly_leaderboard"),
    path("monthly/", MonthlyLeaderboardView.as_view(), name="monthly_leaderboard"),
    path("rank/", UserRankView.as_view(), name="user_rank"),
    path("history/", RankingHistoryView.as_view(), name="ranking_history"),
]

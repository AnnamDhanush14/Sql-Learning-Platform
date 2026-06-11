from django.urls import path
from apps.gamification.views import (
    UserWalletView,
    UserStreakView,
    XPTransactionHistoryView,
    CoinTransactionHistoryView,
    RewardClaimView
)

app_name = "gamification"

urlpatterns = [
    path("wallet/", UserWalletView.as_view(), name="wallet_detail"),
    path("xp/", XPTransactionHistoryView.as_view(), name="xp_history"),
    path("coins/", CoinTransactionHistoryView.as_view(), name="coins_history"),
    path("streak/", UserStreakView.as_view(), name="streak_detail"),
    path("rewards/claim/", RewardClaimView.as_view(), name="reward_claim"),
]

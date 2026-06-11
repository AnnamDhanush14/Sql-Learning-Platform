from django.contrib import admin
from apps.gamification.models import (
    XPTransaction,
    CoinTransaction,
    UserWallet,
    UserStreak,
    RewardClaim
)


class ReadOnlyTransactionAdmin(admin.ModelAdmin):
    """Base admin override preventing inserts, updates, and deletes of ledger transactions."""
    
    def has_add_permission(self, request, obj=None) -> bool:
        return False

    def has_change_permission(self, request, obj=None) -> bool:
        return False

    def has_delete_permission(self, request, obj=None) -> bool:
        return False


class XPTransactionAdmin(ReadOnlyTransactionAdmin):
    list_display = ("user", "amount", "transaction_type", "reference_id", "balance_after", "created_at")
    list_filter = ("transaction_type", "created_at")
    search_fields = ("user__username", "user__email", "description")
    readonly_fields = [
        "user", "amount", "transaction_type", "reference_id",
        "balance_after", "description", "created_at"
    ]


class CoinTransactionAdmin(ReadOnlyTransactionAdmin):
    list_display = ("user", "amount", "transaction_type", "reference_id", "balance_after", "created_at")
    list_filter = ("transaction_type", "created_at")
    search_fields = ("user__username", "user__email", "description")
    readonly_fields = [
        "user", "amount", "transaction_type", "reference_id",
        "balance_after", "description", "created_at"
    ]


class UserWalletAdmin(admin.ModelAdmin):
    list_display = ("user", "xp_balance", "coin_balance", "platform_level", "updated_at")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("user", "xp_balance", "coin_balance", "platform_level", "updated_at")

    def has_add_permission(self, request, obj=None) -> bool:
        return False


class UserStreakAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "current_streak",
        "longest_streak",
        "last_activity_date",
        "freeze_count",
        "freeze_used_today"
    )
    list_filter = ("last_activity_date", "freeze_used_today")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("user", "updated_at")


class RewardClaimAdmin(admin.ModelAdmin):
    list_display = ("user", "reward_type", "coin_cost", "claimed_at")
    list_filter = ("reward_type", "claimed_at")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("user", "reward_type", "coin_cost", "claim_metadata", "claimed_at")

    def has_add_permission(self, request, obj=None) -> bool:
        return False


admin.site.register(XPTransaction, XPTransactionAdmin)
admin.site.register(CoinTransaction, CoinTransactionAdmin)
admin.site.register(UserWallet, UserWalletAdmin)
admin.site.register(UserStreak, UserStreakAdmin)
admin.site.register(RewardClaim, RewardClaimAdmin)

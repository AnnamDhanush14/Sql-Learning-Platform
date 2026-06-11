from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from apps.authentication.models import User, RefreshToken, LoginAttempt, PasswordReset

class UserAdmin(BaseUserAdmin):
    """Custom UserAdmin configuration mapping User model attributes in admin panel."""
    list_display = ("username", "email", "display_name", "is_email_verified", "is_staff", "is_active")
    list_filter = ("is_staff", "is_superuser", "is_active", "is_email_verified")
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Personal info", {"fields": ("email", "display_name", "avatar_url", "bio", "country_code", "timezone")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Important dates", {"fields": ("last_login", "last_active", "date_joined")}),
    )
    search_fields = ("username", "email", "display_name")
    ordering = ("username",)
    readonly_fields = ("date_joined", "last_active")


class RefreshTokenAdmin(admin.ModelAdmin):
    """Admin representation of issued refresh tokens."""
    list_display = ("user", "family_id", "is_revoked", "issued_at", "expires_at", "ip_address")
    list_filter = ("is_revoked", "issued_at", "expires_at")
    search_fields = ("user__username", "user__email", "token_hash", "family_id")
    readonly_fields = ("user", "token_hash", "family_id", "issued_at", "expires_at", "user_agent", "ip_address")


class LoginAttemptAdmin(admin.ModelAdmin):
    """Admin configuration for viewing security audit trails of login attempts."""
    list_display = ("username_attempted", "ip_address", "was_successful", "failure_reason", "attempted_at")
    list_filter = ("was_successful", "failure_reason", "attempted_at")
    search_fields = ("username_attempted", "ip_address")
    readonly_fields = ("username_attempted", "ip_address", "user_agent", "was_successful", "failure_reason", "attempted_at")


class PasswordResetAdmin(admin.ModelAdmin):
    """Admin view mapping password resets logs."""
    list_display = ("user", "is_used", "created_at", "expires_at", "ip_address")
    list_filter = ("is_used", "created_at", "expires_at")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("user", "token_hash", "is_used", "created_at", "expires_at", "ip_address")


admin.site.register(User, UserAdmin)
admin.site.register(RefreshToken, RefreshTokenAdmin)
admin.site.register(LoginAttempt, LoginAttemptAdmin)
admin.site.register(PasswordReset, PasswordResetAdmin)

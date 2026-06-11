from django.contrib import admin
from apps.sandbox.models import SandboxDataset, QuerySubmission, QueryExecution, ValidationResult


class SandboxDatasetAdmin(admin.ModelAdmin):
    """Admin configuration representing dataset schema presets."""
    list_display = ("name", "schema_name", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "schema_name")


class QuerySubmissionAdmin(admin.ModelAdmin):
    """Admin panel displaying graded level solutions submissions."""
    list_display = (
        "user",
        "level",
        "is_correct",
        "is_daily_challenge",
        "attempt_number",
        "execution_time_ms",
        "result_row_count",
        "xp_earned",
        "coins_earned",
        "submitted_at"
    )
    list_filter = ("is_correct", "is_daily_challenge", "submitted_at")
    search_fields = ("user__username", "user__email", "sql_query")
    readonly_fields = ("submitted_at", "result_data", "xp_breakdown")


class QueryExecutionAdmin(admin.ModelAdmin):
    """Admin display representing database-side execution logs audits."""
    list_display = (
        "user",
        "execution_context",
        "was_blocked",
        "is_success",
        "execution_time_ms",
        "rows_returned",
        "executed_at"
    )
    list_filter = ("was_blocked", "is_success", "execution_context", "executed_at")
    search_fields = ("user__username", "user__email", "sql_query", "block_reason", "error_message")
    readonly_fields = ("executed_at",)


class ValidationResultAdmin(admin.ModelAdmin):
    """Admin panel displaying structural AST checks analysis reports."""
    list_display = ("query_execution", "is_valid", "validated_at")
    list_filter = ("is_valid", "validated_at")
    readonly_fields = ("query_execution", "is_valid", "errors", "validated_at")

    def has_add_permission(self, request, obj=None) -> bool:
        return False


admin.site.register(SandboxDataset, SandboxDatasetAdmin)
admin.site.register(QuerySubmission, QuerySubmissionAdmin)
admin.site.register(QueryExecution, QueryExecutionAdmin)
admin.site.register(ValidationResult, ValidationResultAdmin)

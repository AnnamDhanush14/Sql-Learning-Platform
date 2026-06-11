from rest_framework import serializers
from apps.sandbox.models import SandboxDataset, QuerySubmission, QueryExecution, ValidationResult


class SQLQueryRequestSerializer(serializers.Serializer):
    """Validates the input parameters for raw SQL query execution and validation endpoints."""
    sql_query = serializers.CharField(required=True, max_length=5000)


class SubmitSolutionRequestSerializer(serializers.Serializer):
    """Validates input payload parameters for level solution submissions."""
    level_id = serializers.IntegerField(required=True)
    sql_query = serializers.CharField(required=True, max_length=5000)
    solve_time_seconds = serializers.IntegerField(required=False, allow_null=True)
    is_daily_challenge = serializers.BooleanField(default=False)


class SandboxDatasetSerializer(serializers.ModelSerializer):
    """Serializes schema configurations and active status details for sandbox datasets."""
    class Meta:
        model = SandboxDataset
        fields = ["id", "name", "schema_name", "description", "is_active", "created_at"]
        read_only_fields = fields


class ValidationResultSerializer(serializers.ModelSerializer):
    """Serializes analysis reports and blocked keywords logs for SQL validation results."""
    class Meta:
        model = ValidationResult
        fields = ["id", "is_valid", "errors", "validated_at"]
        read_only_fields = fields


class QueryExecutionSerializer(serializers.ModelSerializer):
    """Serializes query execution audit logs, embedding detailed validation details."""
    validation = ValidationResultSerializer(read_only=True)

    class Meta:
        model = QueryExecution
        fields = [
            "id", "sql_query", "execution_context", "was_blocked",
            "block_reason", "execution_time_ms", "rows_returned",
            "is_success", "error_message", "executed_at", "validation"
        ]
        read_only_fields = fields


class QuerySubmissionSerializer(serializers.ModelSerializer):
    """Serializes graded level submissions, correctness evaluations, and reward earnings."""
    class Meta:
        model = QuerySubmission
        fields = [
            "id", "level", "sql_query", "is_correct", "is_daily_challenge",
            "attempt_number", "execution_time_ms", "result_row_count",
            "result_data", "error_message", "error_code", "xp_earned",
            "coins_earned", "xp_breakdown", "time_to_solve_seconds", "submitted_at"
        ]
        read_only_fields = fields

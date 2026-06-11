import uuid
from django.db import models
from django.conf import settings
from apps.levels.models import Level


class SandboxDataset(models.Model):
    """Represents a configuration metadata for schema datasets in the playground sandbox."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    schema_name = models.CharField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "sandbox_sandboxdataset"

    def __str__(self) -> str:
        return self.name


class QuerySubmission(models.Model):
    """Logs a user's final solution query submissions to a specific level for grading."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="submissions"
    )
    level = models.ForeignKey(
        Level,
        on_delete=models.RESTRICT,
        related_name="submissions"
    )
    sql_query = models.TextField()
    is_correct = models.BooleanField()
    is_daily_challenge = models.BooleanField(default=False)
    attempt_number = models.SmallIntegerField()
    execution_time_ms = models.IntegerField(null=True, blank=True)
    result_row_count = models.IntegerField(null=True, blank=True)
    result_data = models.JSONField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)
    error_code = models.CharField(max_length=10, null=True, blank=True)
    xp_earned = models.SmallIntegerField(default=0)
    coins_earned = models.SmallIntegerField(default=0)
    xp_breakdown = models.JSONField(null=True, blank=True)
    time_to_solve_seconds = models.IntegerField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "sandbox_submission"
        ordering = ["-submitted_at"]
        indexes = [
            models.Index(fields=["user", "level", "-submitted_at"]),
            models.Index(
                fields=["user", "level", "is_correct"],
                condition=models.Q(is_correct=True),
                name="idx_submission_correct"
            ),
        ]

    def __str__(self) -> str:
        status = "Correct" if self.is_correct else "Incorrect"
        return f"{self.user.username} - Level {self.level_id} ({status})"


class QueryExecution(models.Model):
    """Low-level log tracking every SQL execution attempt in the sandbox DB."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="executions"
    )
    submission = models.ForeignKey(
        QuerySubmission,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="execution_logs"
    )
    sql_query = models.TextField()
    execution_context = models.CharField(max_length=30)  # e.g. execute, validate, submit
    was_blocked = models.BooleanField(default=False)
    block_reason = models.CharField(max_length=200, null=True, blank=True)
    execution_time_ms = models.IntegerField(null=True, blank=True)
    rows_returned = models.IntegerField(null=True, blank=True)
    is_success = models.BooleanField(default=True)
    error_message = models.TextField(null=True, blank=True)
    executed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "sandbox_executionlog"
        ordering = ["-executed_at"]

    def __str__(self) -> str:
        status = "Success" if self.is_success and not self.was_blocked else "Failed"
        return f"{self.user.username} Exec - {status} ({self.execution_context})"


class ValidationResult(models.Model):
    """Stores query check violations and parsing analysis reports."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    query_execution = models.OneToOneField(
        QueryExecution,
        on_delete=models.CASCADE,
        related_name="validation"
    )
    is_valid = models.BooleanField()
    errors = models.JSONField(default=list)
    validated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "sandbox_validationresult"

    def __str__(self) -> str:
        status = "Valid" if self.is_valid else "Invalid"
        return f"Validation {status} for Exec {self.query_execution_id}"

from django.urls import path
from apps.sandbox.views import (
    ExecuteQueryView,
    ValidateQueryView,
    SubmitSolutionView,
    SubmissionHistoryView,
    ExecutionHistoryView
)

app_name = "sandbox"

urlpatterns = [
    path("execute/", ExecuteQueryView.as_view(), name="execute_query"),
    path("validate/", ValidateQueryView.as_view(), name="validate_query"),
    path("submit/", SubmitSolutionView.as_view(), name="submit_solution"),
    path("submissions/", SubmissionHistoryView.as_view(), name="submission_history"),
    path("executions/", ExecutionHistoryView.as_view(), name="execution_history"),
]

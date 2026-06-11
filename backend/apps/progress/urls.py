from django.urls import path
from apps.progress.views import (
    ProgressSummaryView,
    CurrentLevelView,
    CompletionStatsView,
    AttemptHistoryView,
    HintUsageStatsView
)

app_name = "progress"

urlpatterns = [
    path("summary/", ProgressSummaryView.as_view(), name="progress_summary"),
    path("current/", CurrentLevelView.as_view(), name="progress_current"),
    path("statistics/", CompletionStatsView.as_view(), name="progress_statistics"),
    path("attempts/", AttemptHistoryView.as_view(), name="progress_attempts"),
    path("hints/", HintUsageStatsView.as_view(), name="progress_hints"),
]

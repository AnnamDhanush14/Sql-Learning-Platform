from django.urls import path
from apps.analytics.views import (
    DashboardAnalyticsView,
    PersonalStatisticsView,
    LearningInsightsView,
    TutorInsightsView,
    ChallengeInsightsView,
    ActivityTimelineView
)

app_name = "analytics"

urlpatterns = [
    path("dashboard/", DashboardAnalyticsView.as_view(), name="dashboard"),
    path("personal/", PersonalStatisticsView.as_view(), name="personal"),
    path("learning/", LearningInsightsView.as_view(), name="learning"),
    path("tutor/", TutorInsightsView.as_view(), name="tutor"),
    path("challenges/", ChallengeInsightsView.as_view(), name="challenges"),
    path("timeline/", ActivityTimelineView.as_view(), name="timeline"),
]

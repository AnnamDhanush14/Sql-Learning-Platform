from django.urls import path
from apps.challenges.views import TodayChallengeView, ChallengeProgressView, ChallengeHistoryView

app_name = "challenges"

urlpatterns = [
    path("today/", TodayChallengeView.as_view(), name="today_challenge"),
    path("progress/", ChallengeProgressView.as_view(), name="challenge_progress"),
    path("history/", ChallengeHistoryView.as_view(), name="challenge_history"),
]

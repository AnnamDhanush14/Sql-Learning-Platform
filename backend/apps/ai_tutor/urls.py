from django.urls import path
from apps.ai_tutor.views import (
    AIConversationSessionView,
    AIChatView,
    AIHintView,
    AIQueryAnalysisView,
    AILearningRecommendationsView,
    AIConversationHistoryView
)

app_name = "ai_tutor"

urlpatterns = [
    path("session/", AIConversationSessionView.as_view(), name="session"),
    path("chat/", AIChatView.as_view(), name="chat"),
    path("hint/", AIHintView.as_view(), name="hint"),
    path("analyze/", AIQueryAnalysisView.as_view(), name="analyze"),
    path("recommendations/", AILearningRecommendationsView.as_view(), name="recommendations"),
    path("history/", AIConversationHistoryView.as_view(), name="history"),
]

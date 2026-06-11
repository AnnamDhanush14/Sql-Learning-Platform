from django.urls import path
from apps.achievements.views import (
    AchievementCatalogView,
    UserAchievementsView,
    AchievementProgressView,
    UserBadgesView
)

app_name = "achievements"

urlpatterns = [
    path("", AchievementCatalogView.as_view(), name="catalog"),
    path("user/", UserAchievementsView.as_view(), name="user_achievements"),
    path("progress/", AchievementProgressView.as_view(), name="progress_list"),
    path("badges/", UserBadgesView.as_view(), name="badges_list"),
]

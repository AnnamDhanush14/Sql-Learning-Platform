from django.urls import path
from apps.profiles.views import UserProfileView

app_name = "profiles"

urlpatterns = [
    path("me/", UserProfileView.as_view(), name="profile_me"),
]

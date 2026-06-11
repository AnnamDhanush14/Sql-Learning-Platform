from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/auth/', include('apps.authentication.urls')),
    path('api/v1/profiles/', include('apps.profiles.urls')),
    path('api/v1/levels/', include('apps.levels.urls')),
    path('api/v1/progress/', include('apps.progress.urls')),
    path('api/v1/gamification/', include('apps.gamification.urls')),
    path('api/v1/achievements/', include('apps.achievements.urls')),
    path('api/v1/challenges/', include('apps.challenges.urls')),
    path('api/v1/leaderboards/', include('apps.leaderboards.urls')),
    path('api/v1/sandbox/', include('apps.sandbox.urls')),
    path('api/v1/ai-tutor/', include('apps.ai_tutor.urls')),
    path('api/v1/notifications/', include('apps.notifications.urls')),
    path('api/v1/analytics/', include('apps.analytics.urls')),
]

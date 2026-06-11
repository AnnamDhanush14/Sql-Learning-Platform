from rest_framework import status
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.achievements.services import AchievementService
from apps.achievements.models import Achievement
from apps.achievements.serializers import (
    AchievementSerializer,
    UserAchievementSerializer,
    AchievementProgressSerializer,
    UserBadgeSerializer
)


class AchievementCatalogView(APIView):
    """Retrieves all active achievements catalog, redacting secrets if locked."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        achievements = Achievement.objects.filter(is_active=True)
        serializer = AchievementSerializer(achievements, many=True, context={"request": request})
        return Response({
            "success": True,
            "data": serializer.data
        })


class UserAchievementsView(APIView):
    """Retrieves list of user earned achievements."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        unlocked = AchievementService.get_user_achievements(request.user)
        serializer = UserAchievementSerializer(unlocked, many=True)
        return Response({
            "success": True,
            "data": serializer.data
        })


class AchievementProgressView(APIView):
    """Retrieves user active progress milestones tracking values."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        progress = AchievementService.get_achievement_progress(request.user)
        serializer = AchievementProgressSerializer(progress, many=True, context={"request": request})
        return Response({
            "success": True,
            "data": serializer.data
        })


class UserBadgesView(APIView):
    """Retrieves user earned badges showcase collection."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        badges = AchievementService.get_badge_collection(request.user)
        serializer = UserBadgeSerializer(badges, many=True)
        return Response({
            "success": True,
            "data": serializer.data
        })

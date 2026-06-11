from typing import Any
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.pagination import LimitOffsetPagination

from apps.analytics.services import AnalyticsService
from apps.analytics.models import DailyActivity
from apps.analytics.serializers import DailyActivitySerializer


class DashboardAnalyticsView(APIView):
    """Retrieves aggregated overview metrics, status indicators, and recent timeline points."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request) -> Response:
        data = AnalyticsService.get_dashboard_analytics(request.user)
        return Response({
            "success": True,
            "data": data
        }, status=status.HTTP_200_OK)


class PersonalStatisticsView(APIView):
    """Retrieves detailed user learning/streak records, compared with community averages."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request) -> Response:
        data = AnalyticsService.get_personal_statistics(request.user)
        return Response({
            "success": True,
            "data": data
        }, status=status.HTTP_200_OK)


class LearningInsightsView(APIView):
    """Provides cognitive details focusing on attempts success rates and struggling concept recommendations."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request) -> Response:
        data = AnalyticsService.get_learning_insights(request.user)
        return Response({
            "success": True,
            "data": data
        }, status=status.HTTP_200_OK)


class TutorInsightsView(APIView):
    """Provides chatbot messaging totals, tokens, and socratic topics lists."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request) -> Response:
        data = AnalyticsService.get_tutor_insights(request.user)
        return Response({
            "success": True,
            "data": data
        }, status=status.HTTP_200_OK)


class ChallengeInsightsView(APIView):
    """Provides daily challenge completion percentages and streaks rates statistics."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request) -> Response:
        data = AnalyticsService.get_challenge_insights(request.user)
        return Response({
            "success": True,
            "data": data
        }, status=status.HTTP_200_OK)


class ActivityTimelineView(APIView, LimitOffsetPagination):
    """Retrieves historical list of user daily activities, paginated."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request) -> Response:
        activities = DailyActivity.objects.filter(user=request.user)
        results = self.paginate_queryset(activities, request, view=self)
        serializer = DailyActivitySerializer(results, many=True)
        return self.get_paginated_response(serializer.data)

    def get_paginated_response(self, data: Any) -> Response:
        return Response({
            "success": True,
            "data": {
                "count": self.count,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data
            }
        }, status=status.HTTP_200_OK)

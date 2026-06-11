from typing import Any
from django.db.models import Count, Q
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import LimitOffsetPagination

from apps.progress.services import ProgressService
from apps.progress.models import UserProgress, LevelAttempt, HintUsage, LevelCompletion
from apps.progress.serializers import (
    UserProgressResponseSerializer,
    CurrentLevelProgressSerializer,
    CompletionStatisticsSerializer,
    LevelAttemptSerializer,
    HintUsageSerializer
)


class ProgressSummaryView(APIView):
    """Retrieves user overall progress indicators."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        progress = ProgressService.get_or_create_progress(request.user)
        serializer = UserProgressResponseSerializer(progress)
        return Response({
            "success": True,
            "data": serializer.data
        })


class CurrentLevelView(APIView):
    """Retrieves current navigation references (Arc, Phase, Level) for the user."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        progress = ProgressService.get_or_create_progress(request.user)
        serializer = CurrentLevelProgressSerializer(progress)
        return Response({
            "success": True,
            "data": serializer.data
        })


class CompletionStatsView(APIView):
    """Calculates aggregated performance statistics metrics."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        user = request.user
        progress = ProgressService.get_or_create_progress(user)

        completions = LevelCompletion.objects.filter(user=user, is_completed=True)
        total_completed = completions.count()
        completed_without_hints = completions.filter(completed_without_hints=True).count()

        # Calculate first try completions via LevelAttempt counts
        first_try_completions = LevelAttempt.objects.filter(user=user)\
            .values("level")\
            .annotate(total=Count("id"), correct=Count("id", filter=Q(is_correct=True)))\
            .filter(total=1, correct=1)\
            .count()

        total_attempts = progress.total_attempts
        correct_attempts = progress.correct_attempts
        accuracy_percentage = (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0.0

        stats = {
            "total_completed": total_completed,
            "completed_without_hints": completed_without_hints,
            "first_try_completions": first_try_completions,
            "accuracy_percentage": round(accuracy_percentage, 2)
        }

        serializer = CompletionStatisticsSerializer(stats)
        return Response({
            "success": True,
            "data": serializer.data
        })


class AttemptHistoryView(APIView, LimitOffsetPagination):
    """Retrieves historical list of user SQL execution attempts, paginated."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        attempts = LevelAttempt.objects.filter(user=request.user).select_related("level")
        results = self.paginate_queryset(attempts, request, view=self)
        serializer = LevelAttemptSerializer(results, many=True)
        return self.get_paginated_response(serializer.data)

    def get_paginated_response(self, data: Any) -> Response:
        # Override paginated response envelope structure
        return Response({
            "success": True,
            "data": {
                "count": self.count,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data
            }
        })


class HintUsageStatsView(APIView, LimitOffsetPagination):
    """Retrieves list of user revealed hints, paginated."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        usages = HintUsage.objects.filter(user=request.user).select_related("level")
        results = self.paginate_queryset(usages, request, view=self)
        serializer = HintUsageSerializer(results, many=True)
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
        })

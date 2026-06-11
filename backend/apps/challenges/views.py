from rest_framework import status
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone

from apps.challenges.services import ChallengeService
from apps.challenges.models import ChallengeCompletion
from apps.challenges.serializers import (
    DailyChallengeSerializer,
    UserChallengeProgressSerializer,
    ChallengeCompletionSerializer
)


class TodayChallengeView(APIView):
    """Retrieves or generates today's daily challenge."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        try:
            today = timezone.localdate()
            challenge = ChallengeService.get_or_create_daily_challenge(today)
            serializer = DailyChallengeSerializer(challenge)
            return Response({
                "success": True,
                "data": serializer.data
            })
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_INTERNAL_ERROR",
                        "message": str(e)
                    }
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ChallengeProgressView(APIView):
    """Retrieves progress tracker details for today's daily challenge."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        try:
            today = timezone.localdate()
            progress = ChallengeService.get_challenge_progress(request.user, today)
            serializer = UserChallengeProgressSerializer(progress)
            return Response({
                "success": True,
                "data": serializer.data
            })
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_INTERNAL_ERROR",
                        "message": str(e)
                    }
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ChallengeHistoryView(APIView):
    """Retrieves the history of completed daily challenges for the authenticated user."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        try:
            completions = ChallengeCompletion.objects.filter(user=request.user).order_by("-completed_at")
            serializer = ChallengeCompletionSerializer(completions, many=True)
            return Response({
                "success": True,
                "data": serializer.data
            })
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_INTERNAL_ERROR",
                        "message": str(e)
                    }
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

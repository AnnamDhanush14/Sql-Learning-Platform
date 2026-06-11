from rest_framework import status
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.leaderboards.models import LeaderboardType, RankingHistory
from apps.leaderboards.services import LeaderboardService
from apps.leaderboards.serializers import (
    LeaderboardRowSerializer,
    UserRankingSerializer,
    RankingHistorySerializer
)


class GlobalLeaderboardView(APIView):
    """Retrieves top 100 players ranked globally by various metrics."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        metric = request.query_params.get("metric", "xp")
        
        # Map query metric to LeaderboardType choices
        metric_map = {
            "xp": LeaderboardType.GLOBAL_XP,
            "level": LeaderboardType.LEVEL,
            "streak": LeaderboardType.STREAK,
            "achievement": LeaderboardType.ACHIEVEMENT
        }
        
        leaderboard_type = metric_map.get(metric.lower())
        if not leaderboard_type:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_INVALID_METRIC",
                        "message": "Invalid ranking metric. Choose from 'xp', 'level', 'streak', 'achievement'."
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            top_players = LeaderboardService.get_top_100_players(leaderboard_type)
            serializer = LeaderboardRowSerializer(top_players, many=True)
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


class WeeklyLeaderboardView(APIView):
    """Retrieves top 100 players ranked by XP earned during the current week."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        try:
            top_players = LeaderboardService.get_top_100_players(LeaderboardType.WEEKLY_XP)
            serializer = LeaderboardRowSerializer(top_players, many=True)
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


class MonthlyLeaderboardView(APIView):
    """Retrieves top 100 players ranked by XP earned during the current month."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        try:
            top_players = LeaderboardService.get_top_100_players(LeaderboardType.MONTHLY_XP)
            serializer = LeaderboardRowSerializer(top_players, many=True)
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


class UserRankView(APIView):
    """Retrieves rank and score status for the authenticated user."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        leaderboard_type_str = request.query_params.get("leaderboard_type", "global_xp")
        
        # Verify choice
        valid_types = [choice[0] for choice in LeaderboardType.choices]
        if leaderboard_type_str not in valid_types:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_INVALID_TYPE",
                        "message": f"Invalid leaderboard type. Valid options: {valid_types}"
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            rank_data = LeaderboardService.get_user_rank(request.user, leaderboard_type_str)
            return Response({
                "success": True,
                "data": rank_data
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


class RankingHistoryView(APIView):
    """Retrieves history of rank placements over time for the authenticated user."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        leaderboard_type_str = request.query_params.get("leaderboard_type", "global_xp")
        
        valid_types = [choice[0] for choice in LeaderboardType.choices]
        if leaderboard_type_str not in valid_types:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_INVALID_TYPE",
                        "message": f"Invalid leaderboard type. Valid options: {valid_types}"
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            history = RankingHistory.objects.filter(
                user=request.user,
                leaderboard_type=leaderboard_type_str
            ).order_by("date")
            serializer = RankingHistorySerializer(history, many=True)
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

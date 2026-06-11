from typing import Any
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import LimitOffsetPagination

from apps.gamification.services import GamificationService
from apps.gamification.models import XPTransaction, CoinTransaction, RewardClaim
from apps.gamification.serializers import (
    UserWalletSerializer,
    XPTransactionSerializer,
    CoinTransactionSerializer,
    UserStreakSerializer,
    RewardClaimSerializer,
    ClaimRewardRequestSerializer
)


class UserWalletView(APIView):
    """Retrieves user wallet cache details (XP, Coins, Platform Level)."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        wallet = GamificationService.get_or_create_wallet(request.user)
        serializer = UserWalletSerializer(wallet)
        return Response({
            "success": True,
            "data": serializer.data
        })


class UserStreakView(APIView):
    """Retrieves current streak parameters and freeze tokens count."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        streak = GamificationService.get_or_create_streak(request.user)
        serializer = UserStreakSerializer(streak)
        return Response({
            "success": True,
            "data": serializer.data
        })


class XPTransactionHistoryView(APIView, LimitOffsetPagination):
    """Retrieves paginated logs of user XP transactions."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        transactions = XPTransaction.objects.filter(user=request.user)
        results = self.paginate_queryset(transactions, request, view=self)
        serializer = XPTransactionSerializer(results, many=True)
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


class CoinTransactionHistoryView(APIView, LimitOffsetPagination):
    """Retrieves paginated logs of user Coin transactions."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        transactions = CoinTransaction.objects.filter(user=request.user)
        results = self.paginate_queryset(transactions, request, view=self)
        serializer = CoinTransactionSerializer(results, many=True)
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


class RewardClaimView(APIView, LimitOffsetPagination):
    """Handles listing (GET) and claiming (POST) of UI settings or freeze tokens."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        claims = RewardClaim.objects.filter(user=request.user).order_by("-claimed_at")
        results = self.paginate_queryset(claims, request, view=self)
        serializer = RewardClaimSerializer(results, many=True)
        return self.get_paginated_response(serializer.data)

    def post(self, request: Request) -> Response:
        serializer = ClaimRewardRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": "Input validation failed.",
                        "details": serializer.errors
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        reward_type = serializer.validated_data["reward_type"]
        coin_cost = serializer.validated_data["coin_cost"]
        metadata = serializer.validated_data["metadata"]

        try:
            claim = GamificationService.claim_reward(
                user=request.user,
                reward_type=reward_type,
                coin_cost=coin_cost,
                metadata=metadata
            )
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": getattr(e, "default_code", "ERR_VALIDATION_FAILED"),
                        "message": str(e)
                    }
                },
                status=getattr(e, "status_code", status.HTTP_400_BAD_REQUEST)
            )

        response_serializer = RewardClaimSerializer(claim)
        return Response({
            "success": True,
            "data": response_serializer.data
        })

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

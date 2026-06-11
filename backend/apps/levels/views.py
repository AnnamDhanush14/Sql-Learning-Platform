from rest_framework import status
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.levels.services import LevelCatalogService
from apps.levels.serializers import (
    ArcSerializer,
    PhaseSerializer,
    LevelListSerializer,
    LevelDetailSerializer,
    LevelHintSerializer,
    HintRevealRequestSerializer
)


class ArcListView(APIView):
    """Endpoints providing all active campaign arcs."""
    permission_classes = [AllowAny]

    def get(self, request: Request) -> Response:
        arcs = LevelCatalogService.get_active_arcs()
        serializer = ArcSerializer(arcs, many=True)
        return Response({
            "success": True,
            "data": serializer.data
        })


class ArcPhaseListView(APIView):
    """Endpoints listing all phases for a campaign arc."""
    permission_classes = [AllowAny]

    def get(self, request: Request, arc_id: int) -> Response:
        try:
            phases = LevelCatalogService.get_phases_for_arc(arc_id)
        except Exception as e:
            status_code = getattr(e, "status_code", status.HTTP_404_NOT_FOUND)
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_NOT_FOUND",
                        "message": str(e)
                    }
                },
                status=status_code
            )

        serializer = PhaseSerializer(phases, many=True)
        return Response({
            "success": True,
            "data": serializer.data
        })


class LevelListView(APIView):
    """Endpoints presenting minimal configurations of published levels."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        arc_id = request.query_params.get("arc_id")
        phase_id = request.query_params.get("phase_id")

        # Parse query filters
        arc_id = int(arc_id) if arc_id and arc_id.isdigit() else None
        phase_id = int(phase_id) if phase_id and phase_id.isdigit() else None

        levels = LevelCatalogService.get_published_levels(arc_id=arc_id, phase_id=phase_id)
        serializer = LevelListSerializer(levels, many=True)
        return Response({
            "success": True,
            "data": serializer.data
        })


class LevelDetailView(APIView):
    """Endpoints retrieving detailed specifications of a level including schemas."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request, level_id: int) -> Response:
        try:
            level = LevelCatalogService.get_level_details(level_id)
        except Exception as e:
            status_code = getattr(e, "status_code", status.HTTP_404_NOT_FOUND)
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_NOT_FOUND",
                        "message": str(e)
                    }
                },
                status=status_code
            )

        serializer = LevelDetailSerializer(level)
        return Response({
            "success": True,
            "data": serializer.data
        })


class HintRevealView(APIView):
    """Endpoint handling the reveal request catalog retrieval of level hints."""
    permission_classes = [IsAuthenticated]

    def post(self, request: Request, level_id: int) -> Response:
        serializer = HintRevealRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": "Validation failed.",
                        "details": serializer.errors
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        tier = serializer.validated_data["tier"]

        try:
            hint = LevelCatalogService.get_hint_details(level_id=level_id, tier=tier)
        except Exception as e:
            status_code = getattr(e, "status_code", status.HTTP_404_NOT_FOUND)
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_NOT_FOUND",
                        "message": str(e)
                    }
                },
                status=status_code
            )

        # In progress or gamification layers, transaction deduct calculations are checked.
        # This endpoint behaves as retrieval catalog returning unlocked hint detail data.
        response_serializer = LevelHintSerializer(hint)
        return Response({
            "success": True,
            "data": response_serializer.data
        })

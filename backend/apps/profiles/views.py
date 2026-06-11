from rest_framework import status
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.profiles.services import ProfileService
from apps.profiles.serializers import UserProfileSerializer


class UserProfileView(APIView):
    """Handles retrieval and updates of the authenticated user's profile."""
    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        user, profile = ProfileService.get_user_profile(request.user)
        serializer = UserProfileSerializer({"user": user, "profile": profile})
        return Response({
            "success": True,
            "data": serializer.data
        })

    def patch(self, request: Request) -> Response:
        serializer = UserProfileSerializer(data=request.data, partial=True)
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

        try:
            user, profile = ProfileService.update_user_profile(
                user=request.user,
                data=serializer.validated_data
            )
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": str(e)
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        updated_serializer = UserProfileSerializer({"user": user, "profile": profile})
        return Response({
            "success": True,
            "data": updated_serializer.data
        })

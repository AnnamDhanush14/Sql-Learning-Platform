from typing import Any
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.pagination import LimitOffsetPagination

from apps.notifications.services import NotificationService
from apps.notifications.models import Notification
from apps.notifications.serializers import (
    NotificationSerializer,
    NotificationPreferenceSerializer
)


class NotificationListView(APIView, LimitOffsetPagination):
    """Retrieves list of user notifications with page offsets and unread counts details."""
    permission_classes = [permissions.IsAuthenticated]
    default_limit = 10

    def get(self, request: Request) -> Response:
        user = request.user
        notifications = Notification.objects.filter(user=user)
        results = self.paginate_queryset(notifications, request, view=self)
        serializer = NotificationSerializer(results, many=True)
        
        unread_count = NotificationService.get_unread_notifications(user).count()
        
        return Response({
            "success": True,
            "data": {
                "unread_count": unread_count,
                "count": self.count,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": serializer.data
            }
        }, status=status.HTTP_200_OK)


class UnreadNotificationListView(APIView, LimitOffsetPagination):
    """Retrieves only the unread notifications list for the current user."""
    permission_classes = [permissions.IsAuthenticated]
    default_limit = 10

    def get(self, request: Request) -> Response:
        user = request.user
        unread_notifications = NotificationService.get_unread_notifications(user)
        results = self.paginate_queryset(unread_notifications, request, view=self)
        serializer = NotificationSerializer(results, many=True)
        
        return Response({
            "success": True,
            "data": {
                "count": self.count,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": serializer.data
            }
        }, status=status.HTTP_200_OK)


class MarkNotificationReadView(APIView):
    """Marks a single in-app notification as read."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request: Request, notification_id: str) -> Response:
        success = NotificationService.mark_as_read(request.user, notification_id)
        if not success:
            return Response({
                "success": False,
                "error": {
                    "code": "ERR_NOT_FOUND",
                    "message": "Notification not found or already dismissed."
                }
            }, status=status.HTTP_404_NOT_FOUND)

        return Response({
            "success": True,
            "data": {
                "notification_id": notification_id,
                "is_read": True
            }
        }, status=status.HTTP_200_OK)


class MarkAllNotificationsReadView(APIView):
    """Marks all unread notifications for a user as read in bulk."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request: Request) -> Response:
        marked_count = NotificationService.mark_all_as_read(request.user)
        return Response({
            "success": True,
            "data": {
                "marked_count": marked_count,
                "message": "All notifications marked as read."
            }
        }, status=status.HTTP_200_OK)


class NotificationPreferenceView(APIView):
    """Retrieves or updates notification preference toggles settings."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request) -> Response:
        prefs = NotificationService.get_or_create_preferences(request.user)
        serializer = NotificationPreferenceSerializer(prefs)
        return Response({
            "success": True,
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    def patch(self, request: Request) -> Response:
        serializer = NotificationPreferenceSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        
        updated_prefs = NotificationService.update_preferences(
            user=request.user,
            data=serializer.validated_data
        )
        response_serializer = NotificationPreferenceSerializer(updated_prefs)
        return Response({
            "success": True,
            "data": response_serializer.data
        }, status=status.HTTP_200_OK)

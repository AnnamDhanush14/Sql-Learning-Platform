from typing import Any
from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from django.views import View

class IsEmailVerified(BasePermission):
    """Custom permission class checking if the user's email has been verified."""

    def has_permission(self, request: Request, view: View) -> bool:
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.is_email_verified
        )


class IsModerator(BasePermission):
    """Custom permission class verifying if user has moderator/staff properties."""

    def has_permission(self, request: Request, view: View) -> bool:
        return bool(
            request.user and
            request.user.is_authenticated and
            (request.user.is_staff or request.user.groups.filter(name="Moderator").exists())
        )


class IsOwner(BasePermission):
    """Object-level permission to only allow owners of an object to access or edit it."""

    def has_object_permission(self, request: Request, view: View, obj: Any) -> bool:
        # Check if the target object has a 'user' or 'owner' relation pointing to request.user
        user_field = getattr(obj, "user", getattr(obj, "owner", None))
        return bool(user_field and user_field == request.user)

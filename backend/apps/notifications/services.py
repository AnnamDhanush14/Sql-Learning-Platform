import logging
from typing import Dict, Any, Optional
from django.db import transaction
from django.utils import timezone
from django.db.models import QuerySet
from django.contrib.auth import get_user_model

from apps.notifications.models import (
    Notification,
    NotificationPreference,
    NotificationDeliveryLog,
    NotificationType
)

logger = logging.getLogger(__name__)
User = get_user_model()


class NotificationService:
    """Service layer coordinating preferences registration, notification generation, and delivery logs."""

    @classmethod
    def get_or_create_preferences(cls, user: User) -> NotificationPreference:
        """Retrieves user notification preferences, auto-creating a default set if missing."""
        prefs, _ = NotificationPreference.objects.get_or_create(user=user)
        return prefs

    @classmethod
    @transaction.atomic
    def update_preferences(cls, user: User, data: Dict[str, bool]) -> NotificationPreference:
        """Atomically updates a user's notification preferences."""
        prefs = cls.get_or_create_preferences(user)
        
        # Keep locking preferences for atomic operations
        prefs = NotificationPreference.objects.select_for_update().get(id=prefs.id)

        # Map input preferences directly to model attributes if present
        for field in [
            "level_completed",
            "achievement_unlocked",
            "badge_earned",
            "daily_challenge_ready",
            "daily_challenge_completed",
            "streak_milestone",
            "leaderboard_rank_change",
            "xp_reward",
            "coin_reward",
            "ai_tutor_recommendation"
        ]:
            if field in data:
                setattr(prefs, field, data[field])

        prefs.save()
        return prefs

    @classmethod
    @transaction.atomic
    def create_notification(
        cls,
        user: User,
        notification_type: str,
        title: str,
        message: str,
        payload: Optional[Dict[str, Any]] = None
    ) -> Optional[Notification]:
        """Generates an in-app notification if user preferences permit, logging delivery status."""
        # 1. Assert preference allows this notification type
        prefs = cls.get_or_create_preferences(user)
        
        # Match type slug to preference field name
        pref_field_name = notification_type.lower()
        is_allowed = getattr(prefs, pref_field_name, True)

        if not is_allowed:
            logger.info(f"User {user.username} has disabled notifications of type '{notification_type}'.")
            return None

        # 2. Create the notification record
        notification = Notification.objects.create(
            user=user,
            notification_type=notification_type,
            title=title,
            message=message,
            payload=payload or {}
        )

        # 3. Log delivery in audit table
        try:
            NotificationDeliveryLog.objects.create(
                notification=notification,
                delivery_channel="in_app",
                status="delivered"
            )
        except Exception as e:
            logger.error(f"Failed to log delivery for notification {notification.id}: {e}")

        return notification

    @classmethod
    @transaction.atomic
    def mark_as_read(cls, user: User, notification_id: str) -> bool:
        """Marks a specific notification as read."""
        try:
            notification = Notification.objects.select_for_update().get(
                id=notification_id,
                user=user,
                is_dismissed=False
            )
            if not notification.is_read:
                notification.is_read = True
                notification.read_at = timezone.now()
                notification.save()
            return True
        except Notification.DoesNotExist:
            return False

        return False

    @classmethod
    @transaction.atomic
    def mark_all_as_read(cls, user: User) -> int:
        """Marks all unread notifications for a user as read."""
        unread_notifications = Notification.objects.select_for_update().filter(
            user=user,
            is_read=False,
            is_dismissed=False
        )
        count = unread_notifications.count()
        if count > 0:
            # We must use bulk update or save individual ones.
            # Using update is faster but won't trigger custom save overrides (we don't have any here).
            unread_notifications.update(
                is_read=True,
                read_at=timezone.now()
            )
        return count

    @classmethod
    def get_unread_notifications(cls, user: User) -> QuerySet[Notification]:
        """Returns all active unread notifications for a user."""
        return Notification.objects.filter(
            user=user,
            is_read=False,
            is_dismissed=False
        )

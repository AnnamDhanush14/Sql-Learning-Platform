from django.urls import path
from apps.notifications.views import (
    NotificationListView,
    UnreadNotificationListView,
    MarkNotificationReadView,
    MarkAllNotificationsReadView,
    NotificationPreferenceView
)

app_name = "notifications"

urlpatterns = [
    path("", NotificationListView.as_view(), name="list"),
    path("unread/", UnreadNotificationListView.as_view(), name="unread-list"),
    path("<uuid:notification_id>/read/", MarkNotificationReadView.as_view(), name="mark-read"),
    path("read-all/", MarkAllNotificationsReadView.as_view(), name="mark-all-read"),
    path("preferences/", NotificationPreferenceView.as_view(), name="preferences"),
]

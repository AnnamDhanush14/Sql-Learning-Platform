from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    """Notifications application configuration registering signal handlers on application initialization."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.notifications"

    def ready(self) -> None:
        import apps.notifications.signals  # noqa

from django.apps import AppConfig


class AnalyticsConfig(AppConfig):
    """Analytics application configuration registering signal handlers on application initialization."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.analytics"

    def ready(self) -> None:
        import apps.analytics.signals  # noqa

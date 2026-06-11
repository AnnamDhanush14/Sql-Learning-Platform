from django.apps import AppConfig


class ProgressConfig(AppConfig):
    """Progress Config registering apps path and loading signals."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.progress"

    def ready(self) -> None:
        import apps.progress.signals

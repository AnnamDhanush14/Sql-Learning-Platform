from django.apps import AppConfig


class GamificationConfig(AppConfig):
    """Gamification Config loading apps paths and signals registration on startup."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.gamification"

    def ready(self) -> None:
        import apps.gamification.signals

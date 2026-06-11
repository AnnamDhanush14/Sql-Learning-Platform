from django.apps import AppConfig


class AchievementsConfig(AppConfig):
    """Achievements application config class registering name and signals ready hook."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.achievements"

    def ready(self) -> None:
        import apps.achievements.signals

from django.apps import AppConfig


class LeaderboardsConfig(AppConfig):
    """Leaderboards application config registering the app name and loading signals ready hook."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.leaderboards"

    def ready(self) -> None:
        import apps.leaderboards.signals

from django.apps import AppConfig


class ChallengesConfig(AppConfig):
    """Daily Challenges application config registering the app name and loading signals ready hook."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.challenges"

    def ready(self) -> None:
        import apps.challenges.signals

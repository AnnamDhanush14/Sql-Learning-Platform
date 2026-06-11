from django.apps import AppConfig


class ProfilesConfig(AppConfig):
    """Profiles application configuration registering the app and importing signals."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.profiles"

    def ready(self) -> None:
        import apps.profiles.signals

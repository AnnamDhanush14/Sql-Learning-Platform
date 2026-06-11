from django.apps import AppConfig


class SandboxConfig(AppConfig):
    """SQL Sandbox application config registering the app name and loading signals ready hook."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.sandbox"

    def ready(self) -> None:
        import apps.sandbox.signals

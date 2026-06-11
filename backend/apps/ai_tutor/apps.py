from django.apps import AppConfig


class AITutorConfig(AppConfig):
    """AI Tutor application configuration setting default auto fields and package namespaces."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.ai_tutor"

    def ready(self) -> None:
        import apps.ai_tutor.signals  # noqa


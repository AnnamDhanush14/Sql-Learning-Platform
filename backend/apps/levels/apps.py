from django.apps import AppConfig


class LevelsConfig(AppConfig):
    """Levels application configuration setting default auto fields and package namespaces."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.levels"

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from apps.progress.models import UserProgress


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_progress(sender, instance, created: bool, **kwargs) -> None:
    """Automatically instantiates a UserProgress summary upon user registration."""
    if created:
        UserProgress.objects.create(user=instance)


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def save_user_progress(sender, instance, **kwargs) -> None:
    """Ensures progress saves propagate triggers on save executions."""
    if hasattr(instance, 'progress'):
        instance.progress.save()

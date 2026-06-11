from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from apps.profiles.models import UserProfile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_profile(sender, instance, created: bool, **kwargs) -> None:
    """Automatically creates a UserProfile object whenever a new User is registered."""
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def save_user_profile(sender, instance, **kwargs) -> None:
    """Ensures profile updates trigger save updates on save events."""
    if hasattr(instance, 'profile'):
        instance.profile.save()

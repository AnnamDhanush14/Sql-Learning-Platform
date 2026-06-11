from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.progress.models import LevelCompletion
from apps.ai_tutor.models import AIConversation


@receiver(post_save, sender=LevelCompletion)
def close_conversations_on_completion(sender, instance, created: bool, **kwargs) -> None:
    """Closes any active AI conversation sessions when a level is successfully completed.
    This ensures that future visits to completed levels start fresh.
    """
    if instance.is_completed:
        AIConversation.objects.filter(
            user=instance.user,
            level=instance.level,
            is_active=True
        ).update(is_active=False)

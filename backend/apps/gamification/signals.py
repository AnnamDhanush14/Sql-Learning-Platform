from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from apps.gamification.models import UserWallet, UserStreak


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_gamification_records(sender, instance, created: bool, **kwargs) -> None:
    """Auto-creates UserWallet and UserStreak summaries on registration."""
    if created:
        UserWallet.objects.create(user=instance)
        UserStreak.objects.create(user=instance)


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def save_gamification_records(sender, instance, **kwargs) -> None:
    """Propagates save validations to wallet and streak records."""
    if hasattr(instance, "wallet"):
        instance.wallet.save()
    if hasattr(instance, "streak"):
        instance.streak.save()

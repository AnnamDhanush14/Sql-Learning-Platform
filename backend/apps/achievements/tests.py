from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.achievements.models import (
    Achievement,
    UserAchievement,
    Badge,
    UserBadge,
    AchievementProgress,
    TriggerType,
    AchievementCategory
)
from apps.achievements.services import AchievementService
from apps.gamification.models import UserWallet, UserStreak
from apps.progress.models import LevelCompletion, LevelAttempt
from apps.levels.models import Arc, Phase, Level, DifficultyChoices

User = get_user_model()


class AchievementTests(APITestCase):
    """Integrates tests verifying achievements locks, incremental progress, secret redacts, and rewards grants."""

    def setUp(self) -> None:
        self.catalog_url = reverse("achievements:catalog")
        self.user_url = reverse("achievements:user_achievements")
        self.progress_url = reverse("achievements:progress_list")
        self.badges_url = reverse("achievements:badges_list")

        # Create level layouts
        self.arc = Arc.objects.create(
            id=1, name="Arc 1", slug="arc-1", subtitle="", story_setting="",
            description="", difficulty_label="", order_index=1, level_range_start=1, level_range_end=5
        )
        self.phase = Phase.objects.create(
            id=1, arc=self.arc, name="Phase 1", slug="phase-1", description="",
            theme="", phase_number=1, level_range_start=1, level_range_end=5, order_index=1
        )
        self.level_1 = Level.objects.create(
            id=1, arc=self.arc, phase=self.phase, title="Level 1", slug="level-1",
            story_scenario="", question_text="", learning_objective="",
            difficulty=DifficultyChoices.BEGINNER, difficulty_label="",
            xp_reward=50, coin_reward=10, order_index=1, is_published=True
        )

        # Create achievements
        self.ach_1 = Achievement.objects.create(
            slug="first-query",
            name="First Query",
            description="Completed your first SQL level.",
            trigger_type=TriggerType.LEVEL_COMPLETE_COUNT,
            trigger_threshold=1,
            xp_reward=100,
            coin_reward=50,
            is_secret=False
        )

        self.ach_secret = Achievement.objects.create(
            slug="secret-explorer",
            name="Secret Explorer",
            description="Found a hidden secret logic.",
            trigger_type=TriggerType.LEVEL_COMPLETE_COUNT,
            trigger_threshold=2,
            xp_reward=200,
            coin_reward=100,
            is_secret=True
        )

        # Create Badge matching Achievement 1 slug
        self.badge_1 = Badge.objects.create(
            slug="first-query",
            name="First Query Badge",
            description="Showcase badge for first query.",
            icon_name="shield",
            category="progress"
        )

        # Create User
        self.user = User.objects.create_user(
            username="achiever_student",
            email="achiever@sqlmentor.dev",
            password="SecurePassword123!"
        )

        # Authenticate
        from rest_framework_simplejwt.tokens import RefreshToken
        jwt_token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jwt_token.access_token}")

    def test_achievement_progress_tracking_and_unlock(self) -> None:
        # User completion of level 1 (Triggers signals -> AchievementService.evaluate_achievements)
        LevelCompletion.objects.create(
            user=self.user,
            level=self.level_1,
            is_completed=True,
            completed_without_hints=True
        )

        # 1. Verify achievement progress created and completed
        progress = AchievementProgress.objects.filter(user=self.user, achievement=self.ach_1).first()
        self.assertIsNotNone(progress)
        self.assertEqual(progress.current_value, 1)
        self.assertTrue(progress.is_unlocked)

        # 2. Verify UserAchievement unlocked
        unlocked = UserAchievement.objects.filter(user=self.user, achievement=self.ach_1).exists()
        self.assertTrue(unlocked)

        # 3. Verify rewards granted to UserWallet
        wallet = UserWallet.objects.get(user=self.user)
        # 100 XP from achievement + 0 from LevelCompletion (since ProgressApp does not call Gamification App directly in stub tests)
        self.assertEqual(wallet.xp_balance, 100)
        self.assertEqual(wallet.coin_balance, 50)

        # 4. Verify Badge granted (since slug matches)
        badge_granted = UserBadge.objects.filter(user=self.user, badge=self.badge_1).exists()
        self.assertTrue(badge_granted)

    def test_secret_achievement_redaction(self) -> None:
        # Secret achievement is locked initially
        response = self.client.get(self.catalog_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify secret achievement is redacted in lists
        secret_repr = next(item for item in response.data["data"] if item["slug"] == "secret-explorer")
        self.assertEqual(secret_repr["name"], "Secret Achievement")
        self.assertEqual(secret_repr["description"], "Complete hidden objectives to unlock.")
        self.assertEqual(secret_repr["icon_name"], "lock")

        # Manually unlock the secret achievement
        AchievementService.evaluate_achievements(
            user=self.user,
            trigger_type=TriggerType.LEVEL_COMPLETE_COUNT,
            value=2
        )

        # Re-fetch catalog
        response2 = self.client.get(self.catalog_url)
        secret_repr2 = next(item for item in response2.data["data"] if item["slug"] == "secret-explorer")
        self.assertEqual(secret_repr2["name"], "Secret Explorer")
        self.assertEqual(secret_repr2["description"], "Found a hidden secret logic.")

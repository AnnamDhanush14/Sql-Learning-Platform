import datetime
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.levels.models import Arc, Phase, Level, DifficultyChoices
from apps.progress.models import LevelCompletion
from apps.achievements.models import Achievement, Badge, UserAchievement, UserBadge, AchievementCategory, TriggerType, BadgeTier
from apps.challenges.models import DailyChallenge, ChallengeCompletion, ChallengeType
from apps.gamification.models import XPTransaction, CoinTransaction, UserStreak, XPTransactionType, CoinTransactionType
from apps.ai_tutor.models import LearningRecommendation
from apps.notifications.models import Notification, NotificationPreference, NotificationType, NotificationDeliveryLog
from apps.notifications.services import NotificationService

User = get_user_model()


class NotificationTests(APITestCase):
    """Integrates tests verifying notifications signals, preferences, read states, and pagination envelopes."""

    def setUp(self) -> None:
        # Create user
        self.user = User.objects.create_user(
            username="student_notif",
            email="notif@sqlmentor.dev",
            password="SecurePassword123!"
        )

        # Create basic level framework for signaling
        self.arc = Arc.objects.create(
            id=1, name="Arc 1", slug="arc-1", subtitle="", story_setting="",
            description="", difficulty_label="", order_index=1, level_range_start=1, level_range_end=5
        )
        self.phase = Phase.objects.create(
            id=1, arc=self.arc, name="Phase 1", slug="phase-1", description="",
            theme="", phase_number=1, level_range_start=1, level_range_end=5, order_index=1
        )
        self.level = Level.objects.create(
            id=1, arc=self.arc, phase=self.phase, title="Level 1", slug="level-1",
            story_scenario="", question_text="", learning_objective="",
            difficulty=DifficultyChoices.BEGINNER, difficulty_label="",
            xp_reward=50, coin_reward=10, order_index=1, is_published=True
        )

        # Authenticate client
        from rest_framework_simplejwt.tokens import RefreshToken
        jwt_token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jwt_token.access_token}")

    def test_preferences_auto_created_and_toggle(self) -> None:
        # 1. Verify preferences exist via GET
        response = self.client.get("/api/v1/notifications/preferences/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(response.data["data"]["xp_reward"], True)

        # 2. Toggle off xp_reward
        payload = {"xp_reward": False}
        response_patch = self.client.patch("/api/v1/notifications/preferences/", payload)
        self.assertEqual(response_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(response_patch.data["data"]["xp_reward"], False)

        # Verify database state
        prefs = NotificationPreference.objects.get(user=self.user)
        self.assertEqual(prefs.xp_reward, False)

    def test_notification_creation_respects_preferences(self) -> None:
        # 1. Disable xp_reward preference
        prefs = NotificationService.get_or_create_preferences(self.user)
        prefs.xp_reward = False
        prefs.save()

        # 2. Trigger XP transaction post_save signal
        XPTransaction.objects.create(
            user=self.user,
            amount=50,
            transaction_type=XPTransactionType.LEVEL_COMPLETE,
            balance_after=500
        )

        # Assert no notification created
        notif_count = Notification.objects.filter(user=self.user, notification_type=NotificationType.XP_REWARD).count()
        self.assertEqual(notif_count, 0)

        # 3. Enable xp_reward preference
        prefs.xp_reward = True
        prefs.save()

        # Trigger XP transaction again
        XPTransaction.objects.create(
            user=self.user,
            amount=100,
            transaction_type=XPTransactionType.LEVEL_COMPLETE,
            balance_after=600
        )

        # Assert notification created and delivery log recorded
        notif = Notification.objects.filter(user=self.user, notification_type=NotificationType.XP_REWARD).first()
        self.assertIsNotNone(notif)
        self.assertEqual(notif.title, "XP Earned!")
        self.assertEqual(notif.is_read, False)
        
        log = NotificationDeliveryLog.objects.filter(notification=notif).first()
        self.assertIsNotNone(log)
        self.assertEqual(log.status, "delivered")

    def test_signals_generate_notifications(self) -> None:
        # A. LevelCompletion -> LEVEL_COMPLETED
        LevelCompletion.objects.create(
            user=self.user,
            level=self.level,
            is_completed=True,
            xp_earned=50,
            coins_earned=10
        )
        self.assertTrue(Notification.objects.filter(user=self.user, notification_type=NotificationType.LEVEL_COMPLETED).exists())

        # B. UserAchievement -> ACHIEVEMENT_UNLOCKED
        ach = Achievement.objects.create(
            slug="first-query", name="First Query", description="Run it",
            icon_name="star", category=AchievementCategory.PROGRESS,
            trigger_type=TriggerType.LEVEL_COMPLETE_COUNT, trigger_threshold=1
        )
        UserAchievement.objects.create(
            user=self.user,
            achievement=ach,
            xp_awarded=100,
            coin_awarded=50
        )
        self.assertTrue(Notification.objects.filter(user=self.user, notification_type=NotificationType.ACHIEVEMENT_UNLOCKED).exists())

        # C. UserBadge -> BADGE_EARNED
        badge = Badge.objects.create(
            slug="apprentice", name="Apprentice", description="", icon_name="star", tier=BadgeTier.BRONZE, category="progress"
        )
        UserBadge.objects.create(
            user=self.user,
            badge=badge
        )
        self.assertTrue(Notification.objects.filter(user=self.user, notification_type=NotificationType.BADGE_EARNED).exists())

        # D. DailyChallenge -> DAILY_CHALLENGE_READY
        DailyChallenge.objects.create(
            date=datetime.date.today(),
            challenge_type=ChallengeType.COMPLETE_LEVEL,
            target_value=1,
            title="Daily Challenge",
            description="Complete it"
        )
        self.assertTrue(Notification.objects.filter(user=self.user, notification_type=NotificationType.DAILY_CHALLENGE_READY).exists())

        # E. ChallengeCompletion -> DAILY_CHALLENGE_COMPLETED
        challenge = DailyChallenge.objects.create(
            date=datetime.date.today() + datetime.timedelta(days=1),
            challenge_type=ChallengeType.COMPLETE_LEVEL,
            target_value=1,
            title="Daily Challenge 2",
            description="Complete it"
        )
        ChallengeCompletion.objects.create(
            user=self.user,
            daily_challenge=challenge,
            streak_count=1,
            xp_awarded=50,
            coin_awarded=20
        )
        self.assertTrue(Notification.objects.filter(user=self.user, notification_type=NotificationType.DAILY_CHALLENGE_COMPLETED).exists())

        # F. UserStreak -> STREAK_MILESTONE
        UserStreak.objects.create(
            user=self.user,
            current_streak=7,
            longest_streak=7
        )
        self.assertTrue(Notification.objects.filter(user=self.user, notification_type=NotificationType.STREAK_MILESTONE).exists())

        # G. CoinTransaction -> COIN_REWARD
        CoinTransaction.objects.create(
            user=self.user,
            amount=50,
            transaction_type=CoinTransactionType.LEVEL_COMPLETE,
            balance_after=150
        )
        self.assertTrue(Notification.objects.filter(user=self.user, notification_type=NotificationType.COIN_REWARD).exists())

        # H. LearningRecommendation -> AI_TUTOR_RECOMMENDATION
        LearningRecommendation.objects.create(
            user=self.user,
            concept_name="Aggregations",
            difficulty="intermediate",
            reasoning="Reinforce aggregate functions."
        )
        self.assertTrue(Notification.objects.filter(user=self.user, notification_type=NotificationType.AI_TUTOR_RECOMMENDATION).exists())

    def test_list_notifications_and_read_state_endpoints(self) -> None:
        # Create unread notifications
        notif_1 = NotificationService.create_notification(self.user, NotificationType.LEVEL_COMPLETED, "N1", "M1")
        notif_2 = NotificationService.create_notification(self.user, NotificationType.ACHIEVEMENT_UNLOCKED, "N2", "M2")
        
        # 1. GET Notifications List
        response_list = self.client.get("/api/v1/notifications/")
        self.assertEqual(response_list.status_code, status.HTTP_200_OK)
        self.assertEqual(response_list.data["success"], True)
        self.assertEqual(response_list.data["data"]["unread_count"], 2)
        self.assertEqual(len(response_list.data["data"]["results"]), 2)

        # 2. Mark Single notification as Read
        response_read = self.client.post(f"/api/v1/notifications/{notif_1.id}/read/")
        self.assertEqual(response_read.status_code, status.HTTP_200_OK)
        self.assertEqual(response_read.data["data"]["is_read"], True)

        # Verify unread list endpoint shows only unread (notif_2)
        response_unread = self.client.get("/api/v1/notifications/unread/")
        self.assertEqual(response_unread.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response_unread.data["data"]["results"]), 1)
        self.assertEqual(response_unread.data["data"]["results"][0]["notification_id"], str(notif_2.id))

        # 3. Mark All notifications Read
        response_read_all = self.client.post("/api/v1/notifications/read-all/")
        self.assertEqual(response_read_all.status_code, status.HTTP_200_OK)
        self.assertEqual(response_read_all.data["data"]["marked_count"], 1)

        # Verify unread count is now 0
        response_list_final = self.client.get("/api/v1/notifications/")
        self.assertEqual(response_list_final.data["data"]["unread_count"], 0)

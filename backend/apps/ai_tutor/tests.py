from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from django.conf import settings

from apps.levels.models import Arc, Phase, Level, LevelHint, HintTierChoices, DifficultyChoices
from apps.sandbox.models import QuerySubmission
from apps.progress.models import UserProgress
from apps.progress.services import ProgressService
from apps.gamification.models import UserWallet, XPTransaction, CoinTransaction
from apps.gamification.services import GamificationService
from apps.ai_tutor.models import AIConversation, AIMessage, HintRequest, QueryAnalysis, LearningRecommendation
from apps.ai_tutor.services import AITutorService

User = get_user_model()


class AITutorTests(APITestCase):
    """Integrates unit and integration tests verifying Socratic chat, hints, query analyses, and curriculum recommendations."""

    def setUp(self) -> None:
        # Enforce testing environment config
        settings.TESTING = True

        # Create basic level framework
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
            story_scenario="Retrieve all records.", question_text="SELECT * FROM table;",
            learning_objective="SELECT query", difficulty=DifficultyChoices.BEGINNER, difficulty_label="",
            xp_reward=50, coin_reward=10, xp_hint_penalty_1=5, xp_hint_penalty_2=10, xp_hint_penalty_3=15,
            order_index=1, is_published=True
        )

        self.hint_tier_1 = LevelHint.objects.create(
            level=self.level_1,
            tier=HintTierChoices.VAGUE,
            hint_text="Look at table structure...",
            xp_penalty=5,
            coin_cost=15
        )

        # Create user
        self.user = User.objects.create_user(
            username="student_tutor",
            email="tutor@sqlmentor.dev",
            password="SecurePassword123!"
        )

        # Initialize progress and wallet (signals auto-create, but make sure they are in database)
        self.progress = ProgressService.get_or_create_progress(self.user)
        self.wallet = GamificationService.get_or_create_wallet(self.user)
        self.wallet.coin_balance = 100
        self.wallet.xp_balance = 500
        self.wallet.save()

        # SimpleJWT Authentication
        from rest_framework_simplejwt.tokens import RefreshToken
        jwt_token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jwt_token.access_token}")

    def test_start_conversation_session_success(self) -> None:
        payload = {"level_id": self.level_1.id}
        response = self.client.post("/api/v1/ai-tutor/session/", payload)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        
        conversation_id = response.data["data"]["conversation_id"]
        conversation = AIConversation.objects.get(id=conversation_id)
        self.assertEqual(conversation.level, self.level_1)
        self.assertEqual(conversation.user, self.user)
        self.assertEqual(conversation.is_active, True)
        
        # Verify initial system and greeting messages
        messages = AIMessage.objects.filter(conversation=conversation)
        self.assertEqual(messages.count(), 2)

    def test_chat_socratic_reply_success(self) -> None:
        # 1. Start session
        conversation = AITutorService.get_or_create_conversation(self.user, self.level_1.id)
        
        # 2. Post a message to session
        payload = {
            "conversation_id": str(conversation.id),
            "message": "Why does SELECT * FROM employees not filter rows?"
        }
        response = self.client.post("/api/v1/ai-tutor/chat/", payload)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertIn("reply", response.data["data"])
        
        reply_text = response.data["data"]["reply"]
        self.assertIn("filter", reply_text.lower())
        
        # Guiding question check
        self.assertTrue(reply_text.endswith("?"))

    def test_generate_hint_free_applied_xp_penalty(self) -> None:
        payload = {
            "level_id": self.level_1.id,
            "tier": 1,
            "unlock_method": "free"
        }
        
        # Clear existing XP transactions
        XPTransaction.objects.filter(user=self.user).delete()
        self.wallet.xp_balance = 500
        self.wallet.save()

        response = self.client.post("/api/v1/ai-tutor/hint/", payload)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(response.data["data"]["xp_penalty_applied"], 5)
        self.assertEqual(response.data["data"]["coins_deducted"], 0)
        
        # Verify user wallet XP deduction
        self.wallet.refresh_from_db()
        self.assertEqual(self.wallet.xp_balance, 495)

    def test_generate_hint_coin_purchase_deducts_coins(self) -> None:
        payload = {
            "level_id": self.level_1.id,
            "tier": 1,
            "unlock_method": "coin_purchase"
        }

        # Clear existing Coin transactions
        CoinTransaction.objects.filter(user=self.user).delete()
        self.wallet.coin_balance = 100
        self.wallet.save()

        response = self.client.post("/api/v1/ai-tutor/hint/", payload)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(response.data["data"]["xp_penalty_applied"], 0)
        self.assertEqual(response.data["data"]["coins_deducted"], 15)
        
        # Verify user wallet Coin deduction
        self.wallet.refresh_from_db()
        self.assertEqual(self.wallet.coin_balance, 85)

    def test_query_analysis_explains_mistake_without_answer(self) -> None:
        # Create an incorrect sandbox submission
        submission = QuerySubmission.objects.create(
            user=self.user,
            level=self.level_1,
            sql_query="SELECT name FROM employees;",
            is_correct=False,
            attempt_number=1,
            error_message="Column name does not exist"
        )
        
        payload = {
            "submission_id": str(submission.id)
        }
        response = self.client.post("/api/v1/ai-tutor/analyze/", payload)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertIn("analysis", response.data["data"])
        self.assertIn("guiding_question", response.data["data"])
        
        analysis_text = response.data["data"]["analysis"]
        guiding_q = response.data["data"]["guiding_question"]
        
        # Socratic rules checks
        self.assertNotIn("SELECT *", analysis_text)
        self.assertTrue(guiding_q.endswith("?"))

    def test_learning_recommendations_workflow(self) -> None:
        # 1. Trigger recommendation generation on-demand
        response_post = self.client.post("/api/v1/ai-tutor/recommendations/", {})
        self.assertEqual(response_post.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response_post.data["success"], True)
        
        concept = response_post.data["data"]["concept_name"]
        self.assertIsNotNone(concept)
        
        # 2. Retrieve recommendation list via GET
        response_get = self.client.get("/api/v1/ai-tutor/recommendations/")
        self.assertEqual(response_get.status_code, status.HTTP_200_OK)
        self.assertEqual(response_get.data["success"], True)
        self.assertEqual(len(response_get.data["data"]), 1)
        self.assertEqual(response_get.data["data"][0]["concept_name"], concept)

    def test_conversation_history_retrieval(self) -> None:
        # Create active conversation
        conversation = AITutorService.get_or_create_conversation(self.user, self.level_1.id)
        
        # Post messages
        AITutorService.generate_chat_response(conversation.id, "Where is employees table?")
        
        # Query GET list of all conversations
        response_list = self.client.get("/api/v1/ai-tutor/history/")
        self.assertEqual(response_list.status_code, status.HTTP_200_OK)
        self.assertEqual(response_list.data["success"], True)
        self.assertEqual(response_list.data["data"]["count"], 1)

        # Query GET messages in the conversation session
        response_history = self.client.get(f"/api/v1/ai-tutor/history/?conversation_id={conversation.id}")
        self.assertEqual(response_history.status_code, status.HTTP_200_OK)
        self.assertEqual(response_history.data["success"], True)
        # Expected: 1 system, 1 assistant greeting, 1 user question, 1 assistant reply = 4 messages
        self.assertEqual(response_history.data["data"]["count"], 4)

from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.levels.models import (
    Arc,
    Phase,
    Level,
    LevelSchema,
    LevelHint,
    UnlockCondition,
    UnlockConditionType,
    DifficultyChoices,
    HintTierChoices
)

User = get_user_model()


class LevelTests(APITestCase):
    """Integrates tests verifying levels app catalog, detail pages, and hints."""

    def setUp(self) -> None:
        # 1. Setup routes
        self.arcs_url = reverse("levels:arc_list")
        self.levels_url = reverse("levels:level_list")

        # 2. Setup mock data
        self.arc = Arc.objects.create(
            id=1,
            name="The Apprentice",
            slug="the-apprentice",
            subtitle="Tagline",
            story_setting="Coffee Shop",
            description="Detail story...",
            difficulty_label="Beginner",
            order_index=1,
            level_range_start=1,
            level_range_end=5,
            icon_name="coffee",
            color_hex="#8B5A2B"
        )

        self.phase = Phase.objects.create(
            id=1,
            arc=self.arc,
            name="First Contact",
            slug="first-contact",
            description="Introduction theme...",
            theme="SELECT queries",
            phase_number=1,
            level_range_start=1,
            level_range_end=5,
            order_index=1
        )

        self.level_1 = Level.objects.create(
            id=1,
            arc=self.arc,
            phase=self.phase,
            title="The First Look",
            slug="the-first-look",
            subtitle="Minimal query",
            story_scenario="Select everything from employees.",
            question_text="SELECT * FROM employees;",
            learning_objective="Intro SELECT",
            difficulty=DifficultyChoices.BEGINNER,
            difficulty_label="Beginner ⭐",
            is_boss_level=False,
            sql_category="SELECT",
            sql_concepts_covered=["SELECT_ALL", "FROM"],
            xp_reward=50,
            coin_reward=10,
            order_index=1,
            is_published=True
        )

        self.level_2 = Level.objects.create(
            id=2,
            arc=self.arc,
            phase=self.phase,
            title="Second step",
            slug="second-step",
            subtitle="Chained query",
            story_scenario="Select names...",
            question_text="SELECT name FROM employees;",
            learning_objective="Intro SELECT names",
            difficulty=DifficultyChoices.BEGINNER,
            difficulty_label="Beginner ⭐⭐",
            is_boss_level=False,
            sql_category="SELECT",
            sql_concepts_covered=["SELECT_COLUMNS"],
            xp_reward=60,
            coin_reward=10,
            order_index=2,
            is_published=True
        )

        self.schema = LevelSchema.objects.create(
            level=self.level_1,
            table_name="employees",
            display_order=1,
            column_definitions=[{"name": "id", "type": "INT"}],
            sample_data=[{"id": 1}],
            row_count_actual=1,
            description="Employees table"
        )

        self.hint = LevelHint.objects.create(
            level=self.level_1,
            tier=HintTierChoices.VAGUE,
            hint_text="Use select.",
            is_ai_generated=False,
            xp_penalty=0,
            coin_cost=0
        )

        # 3. Setup Authenticated Session for protected routes
        self.user = User.objects.create_user(
            username="student_tester",
            email="tester@sqlmentor.dev",
            password="SecurePassword123!"
        )
        from rest_framework_simplejwt.tokens import RefreshToken
        jwt_token = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {jwt_token.access_token}")

    def test_arc_retrieval_success(self) -> None:
        response = self.client.get(self.arcs_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(len(response.data["data"]), 1)
        self.assertEqual(response.data["data"][0]["name"], "The Apprentice")

    def test_phase_retrieval_success(self) -> None:
        url = reverse("levels:arc_phase_list", kwargs={"arc_id": self.arc.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(len(response.data["data"]), 1)
        self.assertEqual(response.data["data"][0]["name"], "First Contact")

    def test_level_list_retrieval_success(self) -> None:
        response = self.client.get(self.levels_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(len(response.data["data"]), 2)
        self.assertEqual(response.data["data"][0]["title"], "The First Look")

    def test_level_detail_retrieval_success(self) -> None:
        url = reverse("levels:level_detail", kwargs={"level_id": self.level_1.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(response.data["data"]["title"], "The First Look")
        self.assertEqual(len(response.data["data"]["schemas"]), 1)
        self.assertEqual(response.data["data"]["schemas"][0]["table_name"], "employees")

    def test_hint_reveal_retrieval_success(self) -> None:
        url = reverse("levels:hint_reveal", kwargs={"level_id": self.level_1.id})
        request_data = {"tier": HintTierChoices.VAGUE, "use_coins": False}
        response = self.client.post(url, request_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["success"], True)
        self.assertEqual(response.data["data"]["hint_text"], "Use select.")

        # Check reveal count increment
        self.hint.refresh_from_db()
        self.assertEqual(self.hint.reveal_count, 1)

    def test_unlock_condition_mapping(self) -> None:
        # Set level 2 unlock requirement on level 1
        condition = UnlockCondition.objects.create(
            level=self.level_2,
            condition_type=UnlockConditionType.PREVIOUS_LEVEL,
            required_level=self.level_1,
            is_mandatory=True
        )
        self.assertEqual(self.level_2.unlock_conditions.count(), 1)
        self.assertEqual(self.level_2.unlock_conditions.first().required_level, self.level_1)

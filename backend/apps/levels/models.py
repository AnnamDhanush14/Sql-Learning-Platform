import uuid
from django.db import models
from django.conf import settings
from django.contrib.postgres.fields import ArrayField


class DifficultyChoices(models.TextChoices):
    BEGINNER = "beginner", "Beginner"
    INTERMEDIATE = "intermediate", "Intermediate"
    ADVANCED = "advanced", "Advanced"
    EXPERT = "expert", "Expert"


class MatchStrategyChoices(models.TextChoices):
    EXACT = "exact", "Exact"
    ORDER_INSENSITIVE = "order_insensitive", "Order Insensitive"
    SUBSET = "subset", "Subset"
    COUNT_ONLY = "count_only", "Count Only"


class HintTierChoices(models.IntegerChoices):
    VAGUE = 1, "Vague"
    DIRECTIONAL = 2, "Directional"
    NEAR_ANSWER = 3, "Near Answer"


class UnlockConditionType(models.TextChoices):
    PREVIOUS_LEVEL = "previous_level", "Previous Level"
    ARC_COMPLETE = "arc_complete", "Arc Complete"
    XP_THRESHOLD = "xp_threshold", "XP Threshold"
    ACHIEVEMENT = "achievement", "Achievement"


class Arc(models.Model):
    """Campaign arcs (e.g. Beginner, Intermediate, Advanced, Expert)"""
    id = models.SmallIntegerField(primary_key=True)
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    subtitle = models.CharField(max_length=200)
    story_setting = models.CharField(max_length=200)
    description = models.TextField()
    difficulty_label = models.CharField(max_length=20)
    order_index = models.SmallIntegerField(unique=True)
    level_range_start = models.SmallIntegerField()
    level_range_end = models.SmallIntegerField()
    completion_badge_slug = models.CharField(max_length=100, null=True, blank=True)
    completion_coin_bonus = models.IntegerField(default=0)
    completion_xp_bonus = models.IntegerField(default=0)
    icon_name = models.CharField(max_length=50)
    color_hex = models.CharField(max_length=7)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "levels_arc"
        ordering = ["order_index"]

    def __str__(self) -> str:
        return self.name


class Phase(models.Model):
    """Phases dividing an arc (e.g., 5 phases per arc)"""
    id = models.SmallIntegerField(primary_key=True)
    arc = models.ForeignKey(Arc, on_delete=models.RESTRICT, related_name="phases")
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100)
    description = models.TextField()
    theme = models.CharField(max_length=200)
    phase_number = models.SmallIntegerField()
    level_range_start = models.SmallIntegerField()
    level_range_end = models.SmallIntegerField()
    order_index = models.SmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "levels_phase"
        unique_together = [("arc", "phase_number")]
        ordering = ["order_index"]

    def __str__(self) -> str:
        return f"{self.arc.name} - Phase {self.phase_number}: {self.name}"


class Level(models.Model):
    """Level metadata configurations mapping progressive levels from 1 to 100+"""
    id = models.SmallIntegerField(primary_key=True)
    arc = models.ForeignKey(Arc, on_delete=models.RESTRICT, related_name="levels")
    phase = models.ForeignKey(Phase, on_delete=models.RESTRICT, related_name="levels")
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    subtitle = models.CharField(max_length=300, null=True, blank=True)
    story_scenario = models.TextField()
    question_text = models.TextField()
    learning_objective = models.TextField()
    difficulty = models.CharField(max_length=20, choices=DifficultyChoices.choices)
    difficulty_label = models.CharField(max_length=30)
    is_boss_level = models.BooleanField(default=False)
    sql_category = models.CharField(max_length=50)
    sql_concepts_covered = ArrayField(models.CharField(max_length=100), default=list)
    xp_reward = models.SmallIntegerField()
    coin_reward = models.SmallIntegerField()
    xp_first_try_bonus = models.SmallIntegerField(default=20)
    xp_speed_bonus = models.SmallIntegerField(default=15)
    xp_hint_penalty_1 = models.SmallIntegerField(default=0)
    xp_hint_penalty_2 = models.SmallIntegerField(default=5)
    xp_hint_penalty_3 = models.SmallIntegerField(default=10)
    time_limit_seconds = models.SmallIntegerField(null=True, blank=True)
    order_index = models.SmallIntegerField(unique=True)
    is_published = models.BooleanField(default=False)
    is_daily_challenge_eligible = models.BooleanField(default=True)
    dataset_theme = models.CharField(max_length=200)
    completion_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "levels_level"
        ordering = ["order_index"]
        indexes = [
            models.Index(fields=["arc", "order_index"]),
            models.Index(fields=["phase", "order_index"]),
            models.Index(
                fields=["is_published", "order_index"],
                condition=models.Q(is_published=True),
                name="idx_level_published"
            ),
            models.Index(fields=["sql_category"]),
        ]

    def __str__(self) -> str:
        return f"Level {self.id}: {self.title}"


class LevelSchema(models.Model):
    """Database tables mapping for specific levels schemas"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    level = models.ForeignKey(Level, on_delete=models.RESTRICT, related_name="schemas")
    table_name = models.CharField(max_length=100)
    display_order = models.SmallIntegerField(default=1)
    column_definitions = models.JSONField()
    sample_data = models.JSONField()
    row_count_actual = models.IntegerField()
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "levels_levelschema"
        unique_together = [("level", "table_name")]
        ordering = ["level", "display_order"]
        indexes = [
            models.Index(fields=["level", "display_order"]),
        ]

    def __str__(self) -> str:
        return f"Level {self.level.id} Schema: {self.table_name}"


class LevelHint(models.Model):
    """3 tiered hints per level"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    level = models.ForeignKey(Level, on_delete=models.RESTRICT, related_name="hints")
    tier = models.SmallIntegerField(choices=HintTierChoices.choices)
    hint_text = models.TextField()
    is_ai_generated = models.BooleanField(default=False)
    xp_penalty = models.SmallIntegerField(default=0)
    coin_cost = models.SmallIntegerField(default=0)
    reveal_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "levels_levelhint"
        unique_together = [("level", "tier")]
        ordering = ["level", "tier"]

    def __str__(self) -> str:
        return f"Level {self.level.id} Hint - Tier {self.tier}"


class ExpectedOutput(models.Model):
    """Expected database execution output for comparison matching"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    level = models.OneToOneField(Level, on_delete=models.RESTRICT, related_name="expected_output")
    expected_columns = models.JSONField()
    expected_rows = models.JSONField()
    row_count = models.IntegerField()
    match_strategy = models.CharField(
        max_length=30,
        choices=MatchStrategyChoices.choices,
        default=MatchStrategyChoices.ORDER_INSENSITIVE
    )
    column_order_matters = models.BooleanField(default=False)
    allow_extra_columns = models.BooleanField(default=False)
    reference_solution = models.TextField()
    explanation = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "levels_expectedoutput"

    def __str__(self) -> str:
        return f"Level {self.level.id} Expected Output"


class AcceptedSolution(models.Model):
    """Alternative valid solutions accepted for comparison"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    level = models.ForeignKey(Level, on_delete=models.RESTRICT, related_name="accepted_solutions")
    solution_sql = models.TextField()
    solution_label = models.CharField(max_length=100)
    is_canonical = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_solutions"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "levels_acceptedsolution"

    def __str__(self) -> str:
        return f"Level {self.level.id} Solution: {self.solution_label}"


class UnlockCondition(models.Model):
    """Prerequisites to unlock a level"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    level = models.ForeignKey(Level, on_delete=models.CASCADE, related_name="unlock_conditions")
    condition_type = models.CharField(max_length=30, choices=UnlockConditionType.choices)
    required_level = models.ForeignKey(
        Level,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="unlocks_conditions"
    )
    required_arc = models.ForeignKey(
        Arc,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="unlocks_conditions"
    )
    required_xp = models.IntegerField(null=True, blank=True)
    required_achievement_slug = models.CharField(max_length=100, null=True, blank=True)
    is_mandatory = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "levels_unlockcondition"

    def __str__(self) -> str:
        return f"Level {self.level.id} Unlock Condition: {self.condition_type}"

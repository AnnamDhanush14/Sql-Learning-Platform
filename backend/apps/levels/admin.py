from django.contrib import admin
from apps.levels.models import (
    Arc,
    Phase,
    Level,
    LevelSchema,
    LevelHint,
    ExpectedOutput,
    AcceptedSolution,
    UnlockCondition
)


class PhaseInline(admin.TabularInline):
    model = Phase
    extra = 1


class ArcAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug", "difficulty_label", "order_index", "is_active")
    list_filter = ("is_active", "difficulty_label")
    search_fields = ("name", "description")
    inlines = [PhaseInline]


class LevelSchemaInline(admin.StackedInline):
    model = LevelSchema
    extra = 1


class LevelHintInline(admin.TabularInline):
    model = LevelHint
    extra = 3


class ExpectedOutputInline(admin.StackedInline):
    model = ExpectedOutput
    can_delete = False


class UnlockConditionInline(admin.TabularInline):
    model = UnlockCondition
    fk_name = "level"
    extra = 1


class LevelAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "arc",
        "phase",
        "difficulty",
        "is_boss_level",
        "is_published",
        "order_index"
    )
    list_filter = ("is_published", "is_boss_level", "difficulty", "arc", "phase")
    search_fields = ("title", "story_scenario", "question_text")
    ordering = ("order_index",)
    inlines = [
        LevelSchemaInline,
        LevelHintInline,
        ExpectedOutputInline,
        UnlockConditionInline
    ]


class LevelSchemaAdmin(admin.ModelAdmin):
    list_display = ("level", "table_name", "display_order", "row_count_actual")
    list_filter = ("table_name",)
    search_fields = ("table_name", "level__title")


class LevelHintAdmin(admin.ModelAdmin):
    list_display = ("level", "tier", "is_ai_generated", "xp_penalty", "coin_cost", "reveal_count")
    list_filter = ("tier", "is_ai_generated")
    search_fields = ("level__title", "hint_text")


class ExpectedOutputAdmin(admin.ModelAdmin):
    list_display = ("level", "row_count", "match_strategy", "column_order_matters")
    list_filter = ("match_strategy", "column_order_matters")


class AcceptedSolutionAdmin(admin.ModelAdmin):
    list_display = ("level", "solution_label", "is_canonical", "created_by", "created_at")
    list_filter = ("is_canonical",)
    search_fields = ("solution_label", "solution_sql", "level__title")


admin.site.register(Arc, ArcAdmin)
admin.site.register(Phase, admin.ModelAdmin)
admin.site.register(Level, LevelAdmin)
admin.site.register(LevelSchema, LevelSchemaAdmin)
admin.site.register(LevelHint, LevelHintAdmin)
admin.site.register(ExpectedOutput, ExpectedOutputAdmin)
admin.site.register(AcceptedSolution, AcceptedSolutionAdmin)
admin.site.register(UnlockCondition, admin.ModelAdmin)

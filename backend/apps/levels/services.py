from typing import List, Optional
from django.db import models
from apps.levels.models import Arc, Phase, Level, LevelHint, LevelSchema
from rest_framework.exceptions import NotFound


class LevelCatalogService:
    """Business services layer for querying Arcs, Phases, Levels, and Hints."""

    @classmethod
    def get_active_arcs(cls) -> List[Arc]:
        """Retrieves all active campaign arcs ordered by index."""
        return list(Arc.objects.filter(is_active=True).order_by("order_index"))

    @classmethod
    def get_phases_for_arc(cls, arc_id: int) -> List[Phase]:
        """Retrieves all phases belonging to a specific campaign arc."""
        if not Arc.objects.filter(id=arc_id, is_active=True).exists():
            raise NotFound(f"Arc with ID {arc_id} not found.")
        return list(Phase.objects.filter(arc_id=arc_id).order_by("order_index"))

    @classmethod
    def get_published_levels(
        cls, arc_id: Optional[int] = None, phase_id: Optional[int] = None
    ) -> List[Level]:
        """Retrieves all published levels, optionally filtered by arc or phase."""
        queryset = Level.objects.filter(is_published=True)
        if arc_id is not None:
            queryset = queryset.filter(arc_id=arc_id)
        if phase_id is not None:
            queryset = queryset.filter(phase_id=phase_id)
        return list(queryset.order_by("order_index"))

    @classmethod
    def get_level_details(cls, level_id: int) -> Level:
        """Retrieves details for a specific level, prefetching schemas."""
        try:
            return Level.objects.prefetch_related("schemas").get(
                id=level_id,
                is_published=True
            )
        except Level.DoesNotExist:
            raise NotFound(f"Level with ID {level_id} not found.")

    @classmethod
    def get_hint_details(cls, level_id: int, tier: int) -> LevelHint:
        """Retrieves a specific hint for a level, verifying existence."""
        # Ensure level exists and is published first
        if not Level.objects.filter(id=level_id, is_published=True).exists():
            raise NotFound(f"Level with ID {level_id} not found.")
            
        try:
            hint = LevelHint.objects.get(level_id=level_id, tier=tier)
            # Increment reveal count analytics
            hint.reveal_count = models.F("reveal_count") + 1
            hint.save(update_fields=["reveal_count"])
            # Fetch fresh value
            hint.refresh_from_db()
            return hint
        except LevelHint.DoesNotExist:
            raise NotFound(f"Hint tier {tier} for level {level_id} not found.")

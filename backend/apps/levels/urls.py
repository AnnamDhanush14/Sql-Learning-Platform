from django.urls import path
from apps.levels.views import (
    ArcListView,
    ArcPhaseListView,
    LevelListView,
    LevelDetailView,
    HintRevealView
)

app_name = "levels"

urlpatterns = [
    path("arcs/", ArcListView.as_view(), name="arc_list"),
    path("arcs/<int:arc_id>/phases/", ArcPhaseListView.as_view(), name="arc_phase_list"),
    path("", LevelListView.as_view(), name="level_list"),
    path("<int:level_id>/", LevelDetailView.as_view(), name="level_detail"),
    path("<int:level_id>/hints/", HintRevealView.as_view(), name="hint_reveal"),
]

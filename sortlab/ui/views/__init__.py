"""
Module views package for SortLab.
"""
from sortlab.ui.views.base_view import BaseView
from sortlab.ui.views.dashboard_view import DashboardView
from sortlab.ui.views.playground_view import PlaygroundView
from sortlab.ui.views.algorithm_select_view import AlgorithmSelectView
from sortlab.ui.views.visualization_view import VisualizationView
from sortlab.ui.views.comparison_view import ComparisonView
from sortlab.ui.views.race_view import RaceView
from sortlab.ui.views.complexity_view import ComplexityView
from sortlab.ui.views.dataset_view import DatasetView
from sortlab.ui.views.learning_view import LearningView
from sortlab.ui.views.reports_view import ReportsView
from sortlab.ui.views.history_view import HistoryView
from sortlab.ui.views.settings_view import SettingsView

__all__ = [
    "BaseView",
    "DashboardView",
    "PlaygroundView",
    "AlgorithmSelectView",
    "VisualizationView",
    "ComparisonView",
    "RaceView",
    "ComplexityView",
    "DatasetView",
    "LearningView",
    "ReportsView",
    "HistoryView",
    "SettingsView",
]

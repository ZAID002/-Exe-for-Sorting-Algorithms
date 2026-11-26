"""
Main application window shell for SortLab.
Integrates the modern sidebar navigation, dynamic stacked views, and system status bar.
"""
from typing import Dict, Optional
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QStackedWidget,
    QStatusBar,
    QLabel,
)

from sortlab.ui.widgets.sidebar import Sidebar
from sortlab.ui.views import (
    DashboardView,
    PlaygroundView,
    AlgorithmSelectView,
    VisualizationView,
    ComparisonView,
    RaceView,
    ComplexityView,
    DatasetView,
    LearningView,
    ReportsView,
    HistoryView,
    SettingsView,
)
from sortlab.utils.logger import get_logger

logger = get_logger("MainWindow")


class MainWindow(QMainWindow):
    """Primary application container window for SortLab."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("SortLab – Sorting Algorithm Visualizer & Performance Analyzer")
        self.resize(1320, 850)
        self.setMinimumSize(1024, 700)

        self._views: Dict[str, QWidget] = {}
        self._init_ui()
        logger.info("MainWindow initialized with all 12 modules.")

    def _init_ui(self) -> None:
        central_widget = QWidget(self)
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. Left Sidebar Navigation
        self.sidebar = Sidebar(self)
        self.sidebar.navigation_requested.connect(self.navigate_to)
        main_layout.addWidget(self.sidebar)

        # 2. Right Content Stack
        self.stack = QStackedWidget(self)
        main_layout.addWidget(self.stack)

        # Initialize all 12 modular views
        self._register_views()

        # Status Bar
        self._init_status_bar()

        # Default to Dashboard view
        self.navigate_to("dashboard")

    def _register_views(self) -> None:
        """Instantiates and registers all 12 application module views."""
        # Dashboard
        dashboard = DashboardView()
        dashboard.navigate_requested.connect(self.navigate_to)
        self._add_view("dashboard", dashboard)

        # Playground
        playground = PlaygroundView()
        playground.navigate_requested.connect(self.navigate_to)
        self._add_view("playground", playground)

        # Algorithm Selection
        algo_select = AlgorithmSelectView()
        algo_select.navigate_requested.connect(self.navigate_to)
        self._add_view("algorithm_select", algo_select)

        # Visualization Modes
        self._add_view("visualization", VisualizationView())

        # Comparison
        self._add_view("comparison", ComparisonView())

        # Race
        self._add_view("race", RaceView())

        # Complexity
        self._add_view("complexity", ComplexityView())

        # Dataset
        self._add_view("dataset", DatasetView())

        # Learning Center
        learning = LearningView()
        learning.navigate_requested.connect(self._on_learning_navigate)
        self._add_view("learning", learning)

        # Reports
        self._add_view("reports", ReportsView())

        # History
        history = HistoryView()
        history.navigate_requested.connect(self._on_learning_navigate)
        self._add_view("history", history)

        # Settings
        self._add_view("settings", SettingsView())

    def _add_view(self, key: str, widget: QWidget) -> None:
        self._views[key] = widget
        self.stack.addWidget(widget)

    def navigate_to(self, key: str) -> None:
        """Switches the visible page in the stacked widget and synchronizes the sidebar."""
        if key in self._views:
            target_widget = self._views[key]
            self.stack.setCurrentWidget(target_widget)
            self.sidebar.set_active_page(key)
            self.status_label_left.setText(f"Active View: {key.replace('_', ' ').title()}")
            logger.debug(f"Navigated to view: {key}")
        else:
            logger.warning(f"Attempted to navigate to unknown view: {key}")

    def _on_learning_navigate(self, page_key: str, algo_name: str = "") -> None:
        """Handles deep linking from Learning Center into Playground with preselected algorithm."""
        self.navigate_to(page_key)
        if algo_name and "playground" in self._views:
            self._views["playground"].set_algorithm(algo_name)

    def _init_status_bar(self) -> None:
        status_bar = QStatusBar(self)
        self.setStatusBar(status_bar)

        self.status_label_left = QLabel("SortLab Operational | Custom QPainter Engine")
        self.status_label_left.setStyleSheet("padding-left: 12px; color: #94a3b8;")
        status_bar.addWidget(self.status_label_left)

        status_label_right = QLabel("Analysis of Algorithms (AOA) Suite  ")
        status_label_right.setStyleSheet("padding-right: 12px; color: #64748b;")
        status_bar.addPermanentWidget(status_label_right)

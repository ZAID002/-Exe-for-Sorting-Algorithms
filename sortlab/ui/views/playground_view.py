"""
Sorting Playground view for SortLab.
Integrates the complete Dataset Configuration and Input Management engine,
algorithm execution controls, custom QPainter visualizer canvas, and animation playback.
"""
from typing import Optional, List
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QLabel,
    QPushButton,
    QComboBox,
)

from sortlab.ui.views.base_view import BaseView
from sortlab.ui.widgets.stat_card import StatCard
from sortlab.ui.widgets.dataset_config_widget import DatasetConfigWidget
from sortlab.ui.widgets.visualizer_canvas import VisualizerCanvas
from sortlab.ui.widgets.playback_bar import PlaybackBar
from sortlab.engine.animation_controller import AnimationController, PlaybackState
from sortlab.services.dataset_service import DatasetService
from sortlab.core.registry import AlgorithmRegistry
from sortlab.core.events import ArraySnapshot
from sortlab.utils.constants import SortOrder


class PlaygroundView(BaseView):
    """Sorting Playground view with live QPainter visualizer and animation controller."""
    navigate_requested = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Sorting Playground",
            subtitle="Configure input dataset, select sorting algorithm, and observe operations.",
            action_text="Reset to Original 🔄",
            parent=parent
        )

        self._service = DatasetService.instance()
        self._controller = AnimationController(self)

        self.header.action_clicked.connect(self._on_reset_to_original_clicked)

        self._build_ui()
        self._wire_signals()

        # Initial load
        self._load_active_algorithm()

    def set_algorithm(self, algo_name: str) -> None:
        """Programmatically selects an algorithm and loads it into canvas."""
        index = self.cmb_algorithm.findText(algo_name, Qt.MatchFlag.MatchContains)
        if index >= 0:
            self.cmb_algorithm.setCurrentIndex(index)
            self._load_active_algorithm()

    def _build_ui(self) -> None:
        # 1. Dataset Configuration & Input Management Widget (Phase 3)
        self.dataset_widget = DatasetConfigWidget(self)
        self.content_layout.addWidget(self.dataset_widget)

        # 2. Algorithm & Execution Parameters Bar
        algo_card = QFrame()
        algo_card.setProperty("class", "card")

        a_layout = QHBoxLayout(algo_card)
        a_layout.setContentsMargins(16, 12, 16, 12)
        a_layout.setSpacing(16)

        # Algorithm Selection
        box_algo = QVBoxLayout()
        box_algo.setSpacing(4)
        lbl_algo = QLabel("SORTING ALGORITHM")
        lbl_algo.setProperty("class", "stat-label")
        self.cmb_algorithm = QComboBox()
        self.cmb_algorithm.addItems([
            "Bubble Sort",
            "Selection Sort",
            "Insertion Sort",
            "Merge Sort",
            "Quick Sort",
            "Heap Sort",
            "Shell Sort",
            "Counting Sort",
            "Radix Sort (LSD)"
        ])
        self.cmb_algorithm.setCurrentText("Bubble Sort")
        box_algo.addWidget(lbl_algo)
        box_algo.addWidget(self.cmb_algorithm)
        a_layout.addLayout(box_algo)

        # Sort Direction
        box_order = QVBoxLayout()
        box_order.setSpacing(4)
        lbl_order = QLabel("DIRECTION")
        lbl_order.setProperty("class", "stat-label")
        self.cmb_order = QComboBox()
        self.cmb_order.addItem("Ascending (▲)", SortOrder.ASCENDING)
        self.cmb_order.addItem("Descending (▼)", SortOrder.DESCENDING)
        box_order.addWidget(lbl_order)
        box_order.addWidget(self.cmb_order)
        a_layout.addLayout(box_order)

        a_layout.addStretch()

        # Reload / Load Algorithm Button
        btn_apply_algo = QPushButton("Load Algorithm Into Canvas ⚡")
        btn_apply_algo.setProperty("class", "btn-primary")
        btn_apply_algo.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_apply_algo.clicked.connect(self._load_active_algorithm)
        a_layout.addWidget(btn_apply_algo)

        self.content_layout.addWidget(algo_card)

        # 3. Live Metrics Row
        metrics_row = QHBoxLayout()
        metrics_row.setSpacing(16)

        self.card_comparisons = StatCard("Comparisons", "0", "Pairwise element checks", "🔍")
        self.card_swaps = StatCard("Swaps / Writes", "0 / 0", "Array mutations", "🔄")
        self.card_active_n = StatCard(
            "Active Dataset",
            f"N = {self._service.size}",
            f"{self._service.distribution_name}",
            "📊"
        )
        self.card_step_info = StatCard("Operation Status", "Ready", "Step 0", "🟢")

        metrics_row.addWidget(self.card_comparisons)
        metrics_row.addWidget(self.card_swaps)
        metrics_row.addWidget(self.card_active_n)
        metrics_row.addWidget(self.card_step_info)
        self.content_layout.addLayout(metrics_row)

        # 4. Custom QPainter Visualizer Canvas Container Frame
        canvas_frame = QFrame()
        canvas_frame.setProperty("class", "card")

        cv_layout = QVBoxLayout(canvas_frame)
        cv_layout.setContentsMargins(12, 12, 12, 12)

        self.canvas = VisualizerCanvas(self)
        self.canvas.setMinimumHeight(340)
        cv_layout.addWidget(self.canvas)

        self.content_layout.addWidget(canvas_frame)

        # 5. Playback Controls Toolbar
        self.playback_bar = PlaybackBar(self._controller, self)
        self.content_layout.addWidget(self.playback_bar)

    def _wire_signals(self) -> None:
        # Controller signals
        self._controller.step_updated.connect(self._on_step_updated)
        self._controller.playback_finished.connect(self._on_playback_finished)

        # Dataset updates
        self.dataset_widget.dataset_updated.connect(self._on_dataset_updated)

        # Algorithm change auto-reloads
        self.cmb_algorithm.currentIndexChanged.connect(self._load_active_algorithm)
        self.cmb_order.currentIndexChanged.connect(self._load_active_algorithm)

    def _load_active_algorithm(self) -> None:
        """Loads selected algorithm and current dataset into AnimationController."""
        algo_name = self.cmb_algorithm.currentText()
        order = self.cmb_order.currentData() or SortOrder.ASCENDING
        data = self._service.current_data

        try:
            algo = AlgorithmRegistry.get(algo_name)
            self._controller.load_algorithm(algo, data, order)

            # Update metrics
            self.card_comparisons.set_value("0")
            self.card_swaps.set_value("0 / 0")
            self.card_active_n.set_value(f"N = {len(data)}")
            self.card_active_n.set_subtext(f"{self._service.distribution_name}")
            self.card_step_info.set_value(f"Ready: {algo.name}")
            self.card_step_info.set_subtext(order.label)

        except Exception as e:
            self.card_step_info.set_value("Error")
            self.card_step_info.set_subtext(str(e))

    def _on_step_updated(self, snapshot: ArraySnapshot) -> None:
        """Invoked when animation controller advances or steps backward."""
        self.canvas.render_snapshot(snapshot)

        self.card_comparisons.set_value(f"{snapshot.comparisons:,}")
        self.card_swaps.set_value(f"{snapshot.swaps:,} / {snapshot.writes:,}")
        self.card_step_info.set_value(f"Step #{snapshot.step_number}")
        self.card_step_info.set_subtext(snapshot.description)

    def _on_playback_finished(self) -> None:
        self.card_step_info.set_value("Completed ✓")
        self.card_step_info.set_subtext("All elements sorted.")

    def _on_dataset_updated(self, data: List[int], summary: dict) -> None:
        """When user modifies dataset via generator or custom input, reload canvas."""
        self._load_active_algorithm()

    def _on_reset_to_original_clicked(self) -> None:
        """Resets the dataset to unmodified original state and reloads algorithm."""
        self._service.reset_to_original()
        self._load_active_algorithm()

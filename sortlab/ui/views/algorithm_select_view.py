"""
Algorithm Selection and Complexity View for SortLab.
Features the full 8-trait theoretical complexity specification,
interactive pseudocode viewer, advantages/disadvantages, and pure execution performance analyzer.
"""
from typing import Optional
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
from sortlab.ui.widgets.algorithm_details_panel import AlgorithmDetailsPanel
from sortlab.ui.widgets.performance_metrics_panel import PerformanceMetricsPanel
from sortlab.core.registry import AlgorithmRegistry


class AlgorithmSelectView(BaseView):
    """Deep-dive theoretical specification and performance benchmark view."""
    navigate_requested = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Algorithm Complexity & Performance Analyzer",
            subtitle="Theoretical Big-O bounds, pseudocode walkthrough, and raw nanosecond benchmarking.",
            action_text="Open in Playground 🧪",
            parent=parent
        )
        self.header.action_clicked.connect(lambda: self.navigate_requested.emit("playground"))

        self._build_ui()
        self._on_algorithm_changed(0)

    def _build_ui(self) -> None:
        # 1. Top Algorithm Selection Toolbar
        sel_card = QFrame()
        sel_card.setProperty("class", "card")

        sc_layout = QHBoxLayout(sel_card)
        sc_layout.setContentsMargins(16, 12, 16, 12)
        sc_layout.setSpacing(16)

        lbl = QLabel("SELECT ALGORITHM:")
        lbl.setProperty("class", "stat-label")
        sc_layout.addWidget(lbl)

        self.cmb_algorithm = QComboBox()
        for algo in AlgorithmRegistry.get_all():
            self.cmb_algorithm.addItem(algo.name, algo.id)

        self.cmb_algorithm.currentIndexChanged.connect(self._on_algorithm_changed)
        sc_layout.addWidget(self.cmb_algorithm)

        sc_layout.addStretch()

        btn_run = QPushButton("Benchmark Active Dataset ⏱️")
        btn_run.setProperty("class", "btn-primary")
        btn_run.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_run.clicked.connect(self._run_benchmark_from_top)
        sc_layout.addWidget(btn_run)

        self.content_layout.addWidget(sel_card)

        # 2. Performance Metrics Panel (Empirical results)
        self.metrics_panel = PerformanceMetricsPanel(self)
        self.content_layout.addWidget(self.metrics_panel)

        # 3. Algorithm Details Panel (Theoretical traits, pseudocode, pros & cons)
        self.details_panel = AlgorithmDetailsPanel(self)
        self.content_layout.addWidget(self.details_panel)

    def _on_algorithm_changed(self, index: int) -> None:
        algo_id = self.cmb_algorithm.currentData()
        if algo_id:
            algo = AlgorithmRegistry.get(algo_id)
            self.details_panel.load_algorithm(algo)
            self.metrics_panel.set_algorithm(algo)

    def _run_benchmark_from_top(self) -> None:
        self.metrics_panel.run_benchmark()

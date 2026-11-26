"""
Dataset Analyzer View for SortLab.
Provides comprehensive distribution profiling, Shannon entropy calculation,
O(n log n) inversion counting, sortedness estimation, and interactive PyQtGraph plots.
"""
import json
from typing import Optional, List
import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QComboBox,
    QSpinBox,
    QFileDialog,
    QMessageBox,
)

from sortlab.ui.views.base_view import BaseView
from sortlab.ui.widgets.stat_card import StatCard
from sortlab.core.dataset import DatasetGenerator
from sortlab.core.dataset_analyzer import DatasetAnalyzer, DatasetProfile
from sortlab.services.dataset_service import DatasetService
from sortlab.utils.constants import DistributionType, DEFAULT_MIN_VAL, DEFAULT_MAX_VAL
from sortlab.utils.validators import format_count


class DatasetView(BaseView):
    """
    Dataset & Distribution Analyzer View.
    Generates, inspects, and analyzes dataset disorder, entropy, and inversion counts with PyQtGraph.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Dataset & Distribution Analyzer",
            subtitle="Generate, inspect, and analyze dataset disorder, entropy, and inversion counts.",
            action_text="Generate & Profile 🎲",
            parent=parent
        )
        self.header.action_clicked.connect(self._generate_and_analyze)

        self._service = DatasetService.instance()
        self._current_profile: Optional[DatasetProfile] = None
        self._current_dataset: List[int] = list(self._service.current_data)

        self._build_ui()
        self._analyze_data(self._current_dataset)

    def _build_ui(self) -> None:
        # 1. Configuration Card
        cfg_card = QFrame()
        cfg_card.setProperty("class", "card")

        c_layout = QVBoxLayout(cfg_card)
        c_layout.setContentsMargins(16, 12, 16, 12)
        c_layout.setSpacing(12)

        # First row of controls
        r1 = QHBoxLayout()
        r1.setSpacing(16)

        # Distribution Pattern
        b_dist = QVBoxLayout()
        b_dist.setSpacing(4)
        l_dist = QLabel("DISTRIBUTION PATTERN:")
        l_dist.setProperty("class", "stat-label")
        self.cmb_dist = QComboBox()
        self.cmb_dist.addItem("Random (Uniform)", DistributionType.RANDOM)
        self.cmb_dist.addItem("Nearly Sorted (~90%)", DistributionType.NEARLY_SORTED)
        self.cmb_dist.addItem("Reversed (Worst Case)", DistributionType.REVERSED)
        self.cmb_dist.addItem("Already Sorted (Best Case)", DistributionType.ALREADY_SORTED)
        self.cmb_dist.addItem("Few Unique (Duplicate-Heavy)", DistributionType.FEW_UNIQUE)
        self.cmb_dist.addItem("Gaussian (Normal Distribution)", DistributionType.GAUSSIAN)
        b_dist.addWidget(l_dist)
        b_dist.addWidget(self.cmb_dist)
        r1.addLayout(b_dist)

        # Array Size
        b_size = QVBoxLayout()
        b_size.setSpacing(4)
        l_size = QLabel("ARRAY SIZE (N):")
        l_size.setProperty("class", "stat-label")
        self.spin_size = QSpinBox()
        self.spin_size.setRange(5, 100000)
        self.spin_size.setValue(len(self._current_dataset) if self._current_dataset else 200)
        b_size.addWidget(l_size)
        b_size.addWidget(self.spin_size)
        r1.addLayout(b_size)

        # Min / Max bounds
        b_min = QVBoxLayout()
        b_min.setSpacing(4)
        l_min = QLabel("MIN VALUE:")
        l_min.setProperty("class", "stat-label")
        self.spin_min = QSpinBox()
        self.spin_min.setRange(-100000, 100000)
        self.spin_min.setValue(DEFAULT_MIN_VAL)
        b_min.addWidget(l_min)
        b_min.addWidget(self.spin_min)
        r1.addLayout(b_min)

        b_max = QVBoxLayout()
        b_max.setSpacing(4)
        l_max = QLabel("MAX VALUE:")
        l_max.setProperty("class", "stat-label")
        self.spin_max = QSpinBox()
        self.spin_max.setRange(-100000, 100000)
        self.spin_max.setValue(DEFAULT_MAX_VAL)
        b_max.addWidget(l_max)
        b_max.addWidget(self.spin_max)
        r1.addLayout(b_max)

        r1.addStretch()
        c_layout.addLayout(r1)

        # Quick size buttons row & action buttons
        r2 = QHBoxLayout()
        r2.setSpacing(8)

        lbl_quick = QLabel("Quick Presets:")
        lbl_quick.setStyleSheet("font-size: 11px; color: #94a3b8; font-weight: 600;")
        r2.addWidget(lbl_quick)

        for sz in [100, 500, 1000, 5000, 10000, 50000, 100000]:
            btn_sz = QPushButton(f"{sz:,}")
            btn_sz.setStyleSheet("font-size: 11px; padding: 3px 8px;")
            btn_sz.clicked.connect(lambda checked=False, s=sz: self.spin_size.setValue(s))
            r2.addWidget(btn_sz)

        r2.addStretch()

        self.btn_generate = QPushButton("🎲  Generate & Profile")
        self.btn_generate.setProperty("class", "btn-primary")
        self.btn_generate.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_generate.clicked.connect(self._generate_and_analyze)
        r2.addWidget(self.btn_generate)

        self.btn_apply = QPushButton("📌  Set as Active Dataset")
        self.btn_apply.setToolTip("Applies this generated dataset across Playground, Comparison, Race, and Complexity views.")
        self.btn_apply.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_apply.clicked.connect(self._apply_as_active)
        r2.addWidget(self.btn_apply)

        self.btn_export = QPushButton("💾  Export Data")
        self.btn_export.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_export.clicked.connect(self._export_dataset)
        r2.addWidget(self.btn_export)

        c_layout.addLayout(r2)
        self.content_layout.addWidget(cfg_card)

        # 2. Statistical Profile Cards Grid
        self.grid = QGridLayout()
        self.grid.setSpacing(14)

        self.c1 = StatCard("Array Size (N)", "0", "Min: 0 • Max: 0 • Mean: 0.0", "🔢")
        self.c2 = StatCard("Inversion Count", "0", "Sortedness: 100.0%", "🔀")
        self.c3 = StatCard("Shannon Entropy", "0.0 bits", "Disorder & Diversity Metric", "📐")
        self.c4 = StatCard("Unique Elements", "0", "Mode: 0 (freq: 0)", "✨")

        self.grid.addWidget(self.c1, 0, 0)
        self.grid.addWidget(self.c2, 0, 1)
        self.grid.addWidget(self.c3, 0, 2)
        self.grid.addWidget(self.c4, 0, 3)

        self.content_layout.addLayout(self.grid)

        # 3. Dual Interactive PyQtGraph Plots
        graphs_frame = QFrame()
        graphs_frame.setProperty("class", "card")
        g_layout = QHBoxLayout(graphs_frame)
        g_layout.setContentsMargins(12, 12, 12, 12)
        g_layout.setSpacing(14)

        pg.setConfigOption("background", "#0f172a")
        pg.setConfigOption("foreground", "#94a3b8")
        pg.setConfigOption("antialias", True)

        # Plot 1: Frequency Histogram
        v_p1 = QVBoxLayout()
        lbl_h = QLabel("FREQUENCY DISTRIBUTION HISTOGRAM")
        lbl_h.setProperty("class", "section-title")
        self.plot_hist = pg.PlotWidget()
        self.plot_hist.setLabel("left", "Frequency (Count)", color="#94a3b8")
        self.plot_hist.setLabel("bottom", "Value Bins", color="#94a3b8")
        self.plot_hist.showGrid(x=False, y=True, alpha=0.25)
        self.plot_hist.setMinimumHeight(300)
        v_p1.addWidget(lbl_h)
        v_p1.addWidget(self.plot_hist)
        g_layout.addLayout(v_p1)

        # Plot 2: Index vs Value Dispersion Plot
        v_p2 = QVBoxLayout()
        lbl_d = QLabel("INDEX VS. VALUE DISPERSION (ORDER PROFILE)")
        lbl_d.setProperty("class", "section-title")
        self.plot_disp = pg.PlotWidget()
        self.plot_disp.setLabel("left", "Array Element Value", color="#94a3b8")
        self.plot_disp.setLabel("bottom", "Array Index (i)", color="#94a3b8")
        self.plot_disp.showGrid(x=True, y=True, alpha=0.25)
        self.plot_disp.setMinimumHeight(300)
        v_p2.addWidget(lbl_d)
        v_p2.addWidget(self.plot_disp)
        g_layout.addLayout(v_p2)

        self.content_layout.addWidget(graphs_frame)

    def _generate_and_analyze(self) -> None:
        """Generates dataset according to controls and updates profile."""
        dist = self.cmb_dist.currentData() or DistributionType.RANDOM
        size = self.spin_size.value()
        min_v = self.spin_min.value()
        max_v = self.spin_max.value()

        if min_v >= max_v:
            QMessageBox.warning(self, "Invalid Range", "Minimum value must be less than maximum value.")
            return

        data = DatasetGenerator.generate(
            size=size,
            distribution=dist,
            min_val=min_v,
            max_val=max_v
        )
        self._current_dataset = data
        self._analyze_data(data)

    def _analyze_data(self, data: List[int]) -> None:
        """Calculates profile metrics and updates stat cards and charts."""
        if not data:
            return

        profile = DatasetAnalyzer.analyze(data)
        self._current_profile = profile

        # Update Stat Cards
        self.c1.update_value(
            format_count(profile.size),
            f"Min: {profile.min_val} • Max: {profile.max_val} • μ: {profile.mean_val} • σ: {profile.std_dev}"
        )
        self.c2.update_value(
            format_count(profile.inversion_count),
            f"Sortedness: {profile.sortedness_pct:.1f}% ({'Ascending' if profile.is_sorted_asc else 'Unsorted'})"
        )
        self.c3.update_value(
            f"{profile.entropy_bits:.2f} bits",
            f"Ratio: {profile.inversion_ratio:.3f} • Disorder Level: {'High' if profile.entropy_bits > 4.5 else 'Low'}"
        )
        self.c4.update_value(
            format_count(profile.unique_count),
            f"Mode: {profile.mode_val} ({profile.mode_frequency:,}x) • Dups: {profile.duplicate_count:,}"
        )

        # Update Histogram
        self.plot_hist.clear()
        bin_centers, counts = DatasetAnalyzer.get_histogram_bins(data, num_bins=25)
        if len(bin_centers) > 0:
            width = (bin_centers[-1] - bin_centers[0]) / max(1, len(bin_centers)) if len(bin_centers) > 1 else 1.0
            bar = pg.BarGraphItem(x=bin_centers, height=counts, width=width * 0.85, brush="#38bdf8")
            self.plot_hist.addItem(bar)

        # Update Dispersion Plot
        self.plot_disp.clear()
        indices, values = DatasetAnalyzer.get_dispersion_points(data, max_samples=1000)
        if len(indices) > 0:
            pen = pg.mkPen(color="#10b981", width=1.5)
            self.plot_disp.plot(indices, values, pen=pen, symbol="o", symbolSize=4, symbolBrush="#10b981")

    def _apply_as_active(self) -> None:
        """Sets the currently analyzed dataset as the global active dataset."""
        if not self._current_dataset:
            return
        self._service.set_custom_data(self._current_dataset)
        QMessageBox.information(
            self,
            "Active Dataset Updated",
            f"Dataset with {len(self._current_dataset):,} items ({self.cmb_dist.currentText()}) is now active across all SortLab modules!"
        )

    def _export_dataset(self) -> None:
        """Exports dataset values to a file."""
        if not self._current_dataset:
            return

        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Export Dataset",
            f"dataset_{len(self._current_dataset)}_items.json",
            "JSON Files (*.json);;CSV Files (*.csv);;Text Files (*.txt)"
        )
        if not file_path:
            return

        try:
            if file_path.endswith(".json"):
                payload = {
                    "size": len(self._current_dataset),
                    "distribution": self.cmb_dist.currentText(),
                    "profile": self._current_profile.to_dict() if self._current_profile else {},
                    "data": self._current_dataset
                }
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(payload, f, indent=2)
            else:
                sep = "," if file_path.endswith(".csv") else "\n"
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(sep.join(str(x) for x in self._current_dataset))

            QMessageBox.information(self, "Export Success", f"Dataset exported successfully to:\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Export Failed", f"Could not export dataset:\n{e}")

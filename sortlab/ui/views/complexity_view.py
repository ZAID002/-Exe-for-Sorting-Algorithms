"""
Complexity Growth Dashboard for SortLab.
Features multi-algorithm benchmarking across varied dataset sizes (100 to 100,000+),
multiple repetitions with mean/median calculation, operations counting,
interactive PyQtGraph growth curves, O(n²) vs O(n log n) comparison,
non-blocking QThread execution with cancellation, and CSV export.
"""
from typing import Optional, List, Dict, Set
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
    QCheckBox,
    QComboBox,
    QLineEdit,
    QProgressBar,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFileDialog,
    QMessageBox,
)

from sortlab.ui.views.base_view import BaseView
from sortlab.core.registry import AlgorithmRegistry
from sortlab.services.growth_service import GrowthService, GrowthBenchmarkWorker, GrowthRunResult
from sortlab.utils.constants import DistributionType, SortOrder
from sortlab.utils.validators import format_duration, format_count
from sortlab.utils.logger import get_logger

logger = get_logger("ComplexityView")

PRESET_SIZES = [100, 500, 1000, 5000, 10000, 50000, 100000]

ALGO_COLORS = [
    "#38bdf8",  # Sky Blue
    "#f59e0b",  # Amber/Yellow
    "#10b981",  # Emerald Green
    "#ec4899",  # Pink
    "#a855f7",  # Purple
    "#06b6d4",  # Cyan
    "#f97316",  # Orange
    "#84cc16",  # Lime
    "#e11d48",  # Rose Red
]


class ComplexityView(BaseView):
    """
    Professional Complexity Growth Dashboard.
    Plots empirical performance growth curves across varying dataset sizes
    against theoretical asymptotic Big-O bounds using interactive PyQtGraph plots.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Complexity Growth & Empirical Benchmarks",
            subtitle="Benchmark multiple algorithms across input sizes (100 to 100,000+) with mean/median statistics.",
            action_text="Run Growth Benchmark 📈",
            parent=parent
        )
        self.header.action_clicked.connect(self._run_growth_benchmark)

        self._worker: Optional[GrowthBenchmarkWorker] = None
        self._results: List[GrowthRunResult] = []
        self._algo_checkboxes: Dict[str, QCheckBox] = {}
        self._size_checkboxes: Dict[int, QCheckBox] = {}

        self._build_ui()

    def _build_ui(self) -> None:
        # 1. Main Controls Container Card
        ctrl_card = QFrame()
        ctrl_card.setProperty("class", "card")

        c_layout = QVBoxLayout(ctrl_card)
        c_layout.setContentsMargins(16, 12, 16, 12)
        c_layout.setSpacing(10)

        # Algorithm Selection Header & Grid
        h_algo_top = QHBoxLayout()
        lbl_algos = QLabel("SELECT ALGORITHMS TO BENCHMARK:")
        lbl_algos.setProperty("class", "stat-label")
        h_algo_top.addWidget(lbl_algos)
        h_algo_top.addStretch()

        btn_preset_comp = QPushButton("⚡ Preset: O(n²) vs O(n log n)")
        btn_preset_comp.setStyleSheet("font-size: 11px; padding: 2px 8px;")
        btn_preset_comp.clicked.connect(self._select_preset_comparison)
        h_algo_top.addWidget(btn_preset_comp)

        btn_all_algos = QPushButton("Select All")
        btn_all_algos.setStyleSheet("font-size: 11px; padding: 2px 8px;")
        btn_all_algos.clicked.connect(self._select_all_algos)
        h_algo_top.addWidget(btn_all_algos)

        btn_clear_algos = QPushButton("Clear")
        btn_clear_algos.setStyleSheet("font-size: 11px; padding: 2px 8px;")
        btn_clear_algos.clicked.connect(self._clear_all_algos)
        h_algo_top.addWidget(btn_clear_algos)

        c_layout.addLayout(h_algo_top)

        # Algorithm Checkboxes Grid
        algo_grid = QGridLayout()
        algo_grid.setSpacing(8)
        default_checked = {"bubble_sort", "insertion_sort", "merge_sort", "quick_sort"}

        for i, algo in enumerate(AlgorithmRegistry.get_all()):
            cb = QCheckBox(algo.name)
            cb.setStyleSheet("font-size: 12px; font-weight: 500; color: #f8fafc;")
            if algo.id.value in default_checked:
                cb.setChecked(True)
            self._algo_checkboxes[algo.id.value] = cb
            algo_grid.addWidget(cb, i // 5, i % 5)

        c_layout.addLayout(algo_grid)

        # Horizontal Divider Line
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #334155; margin: 4px 0;")
        c_layout.addWidget(sep)

        # Dataset Sizes Row
        h_size_top = QHBoxLayout()
        lbl_sizes = QLabel("INPUT SIZES (N):")
        lbl_sizes.setProperty("class", "stat-label")
        h_size_top.addWidget(lbl_sizes)
        h_size_top.addSpacing(12)

        default_sizes = {100, 500, 1000, 5000}
        for sz in PRESET_SIZES:
            cb_sz = QCheckBox(f"{sz:,}")
            cb_sz.setStyleSheet("font-size: 12px; font-weight: 500; color: #cbd5e1;")
            if sz in default_sizes:
                cb_sz.setChecked(True)
            self._size_checkboxes[sz] = cb_sz
            h_size_top.addWidget(cb_sz)

        h_size_top.addSpacing(16)
        lbl_custom = QLabel("Custom Sizes:")
        lbl_custom.setStyleSheet("font-size: 11px; color: #94a3b8;")
        h_size_top.addWidget(lbl_custom)

        self.txt_custom_sizes = QLineEdit()
        self.txt_custom_sizes.setPlaceholderText("e.g. 250, 2500, 15000")
        self.txt_custom_sizes.setMaximumWidth(160)
        h_size_top.addWidget(self.txt_custom_sizes)
        h_size_top.addStretch()

        c_layout.addLayout(h_size_top)

        # Parameters & Action Row
        h_params = QHBoxLayout()
        h_params.setSpacing(12)

        # Distribution Pattern
        b_dist = QVBoxLayout()
        b_dist.setSpacing(2)
        l_d = QLabel("DATASET PATTERN:")
        l_d.setProperty("class", "stat-label")
        self.cmb_dist = QComboBox()
        self.cmb_dist.addItem("Random (Uniform)", DistributionType.RANDOM)
        self.cmb_dist.addItem("Already Sorted (Best Case)", DistributionType.ALREADY_SORTED)
        self.cmb_dist.addItem("Reverse Sorted (Worst Case)", DistributionType.REVERSED)
        self.cmb_dist.addItem("Nearly Sorted (~90%)", DistributionType.NEARLY_SORTED)
        self.cmb_dist.addItem("Duplicate-Heavy (Few Unique)", DistributionType.FEW_UNIQUE)
        b_dist.addWidget(l_d)
        b_dist.addWidget(self.cmb_dist)
        h_params.addLayout(b_dist)

        # Repetitions
        b_reps = QVBoxLayout()
        b_reps.setSpacing(2)
        l_r = QLabel("REPETITIONS:")
        l_r.setProperty("class", "stat-label")
        self.cmb_reps = QComboBox()
        self.cmb_reps.addItem("1 Repetition (Fast)", 1)
        self.cmb_reps.addItem("3 Repetitions (Recommended)", 3)
        self.cmb_reps.addItem("5 Repetitions (High Accuracy)", 5)
        self.cmb_reps.addItem("10 Repetitions (Rigorous)", 10)
        self.cmb_reps.setCurrentIndex(1)
        b_reps.addWidget(l_r)
        b_reps.addWidget(self.cmb_reps)
        h_params.addLayout(b_reps)

        # Metric to Plot
        b_met = QVBoxLayout()
        b_met.setSpacing(2)
        l_m = QLabel("PLOT METRIC (Y-AXIS):")
        l_m.setProperty("class", "stat-label")
        self.cmb_metric = QComboBox()
        self.cmb_metric.addItem("Mean Execution Time", "mean_time")
        self.cmb_metric.addItem("Median Execution Time", "median_time")
        self.cmb_metric.addItem("Comparisons Count", "comparisons")
        self.cmb_metric.addItem("Swaps Count", "swaps")
        self.cmb_metric.addItem("Writes Count", "writes")
        self.cmb_metric.addItem("Total Operations", "total_ops")
        self.cmb_metric.currentIndexChanged.connect(self._refresh_plot)
        b_met.addWidget(l_m)
        b_met.addWidget(self.cmb_metric)
        h_params.addLayout(b_met)

        # Scale Mode
        b_scale = QVBoxLayout()
        b_scale.setSpacing(2)
        l_s = QLabel("AXIS SCALE:")
        l_s.setProperty("class", "stat-label")
        self.cmb_scale = QComboBox()
        self.cmb_scale.addItem("Linear Scale", False)
        self.cmb_scale.addItem("Logarithmic Scale (Log-Y)", True)
        self.cmb_scale.currentIndexChanged.connect(self._refresh_plot)
        b_scale.addWidget(l_s)
        b_scale.addWidget(self.cmb_scale)
        h_params.addLayout(b_scale)

        h_params.addStretch()

        # Action Buttons
        self.btn_run = QPushButton("▶️  Run Growth Benchmark")
        self.btn_run.setProperty("class", "btn-primary")
        self.btn_run.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_run.clicked.connect(self._run_growth_benchmark)
        h_params.addWidget(self.btn_run)

        self.btn_cancel = QPushButton("⏹️  Cancel")
        self.btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.clicked.connect(self._cancel_benchmark)
        h_params.addWidget(self.btn_cancel)

        self.btn_export_csv = QPushButton("💾  Export CSV")
        self.btn_export_csv.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_export_csv.clicked.connect(self._export_to_csv)
        h_params.addWidget(self.btn_export_csv)

        c_layout.addLayout(h_params)
        self.content_layout.addWidget(ctrl_card)

        # 2. Progress Indicator Bar
        self.progress_frame = QFrame()
        self.progress_frame.setProperty("class", "card")
        self.progress_frame.setStyleSheet("padding: 8px 14px;")
        pr_layout = QVBoxLayout(self.progress_frame)
        pr_layout.setContentsMargins(4, 4, 4, 4)
        pr_layout.setSpacing(4)

        self.lbl_progress_status = QLabel("Ready to benchmark. Select algorithms and input sizes above.")
        self.lbl_progress_status.setStyleSheet("font-size: 12px; color: #94a3b8; font-weight: 500;")
        pr_layout.addWidget(self.lbl_progress_status)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(8)
        pr_layout.addWidget(self.progress_bar)

        self.content_layout.addWidget(self.progress_frame)

        # 3. Interactive PyQtGraph Plot Card
        plot_card = QFrame()
        plot_card.setProperty("class", "card")
        plot_card.setMinimumHeight(440)

        p_layout = QVBoxLayout(plot_card)
        p_layout.setContentsMargins(12, 12, 12, 12)

        lbl_plot_head = QLabel("EMPIRICAL COMPLEXITY GROWTH CURVES (PYQTGRAPH)")
        lbl_plot_head.setProperty("class", "section-title")
        p_layout.addWidget(lbl_plot_head)

        pg.setConfigOption("background", "#0f172a")
        pg.setConfigOption("foreground", "#94a3b8")
        pg.setConfigOption("antialias", True)

        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setLabel("left", "Mean Execution Time (µs)", color="#94a3b8")
        self.plot_widget.setLabel("bottom", "Dataset Size (N)", color="#94a3b8")
        self.plot_widget.showGrid(x=True, y=True, alpha=0.25)
        self.plot_widget.addLegend(offset=(10, 10))
        p_layout.addWidget(self.plot_widget)

        self.content_layout.addWidget(plot_card)

        # 4. Results Data Table Card
        table_card = QFrame()
        table_card.setProperty("class", "card")

        t_layout = QVBoxLayout(table_card)
        t_layout.setContentsMargins(12, 12, 12, 12)

        lbl_tbl = QLabel("AGGREGATE MEASUREMENTS TABLE (MEAN & MEDIAN)")
        lbl_tbl.setProperty("class", "section-title")
        t_layout.addWidget(lbl_tbl)

        self.table = QTableWidget(0, 12)
        self.table.setHorizontalHeaderLabels([
            "Algorithm", "Size (N)", "Distribution", "Reps", "Mean Time", "Median Time",
            "Min Time", "Max Time", "Std Dev", "Comparisons", "Swaps", "Writes"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setMinimumHeight(240)
        t_layout.addWidget(self.table)

        self.content_layout.addWidget(table_card)

    def _select_preset_comparison(self) -> None:
        """Selects classic O(n²) vs O(n log n) algorithms."""
        target = {"bubble_sort", "insertion_sort", "merge_sort", "quick_sort"}
        for k, cb in self._algo_checkboxes.items():
            cb.setChecked(k in target)

    def _select_all_algos(self) -> None:
        for cb in self._algo_checkboxes.values():
            cb.setChecked(True)

    def _clear_all_algos(self) -> None:
        for cb in self._algo_checkboxes.values():
            cb.setChecked(False)

    def _get_selected_sizes(self) -> List[int]:
        """Collects chosen preset and custom sizes."""
        sizes: Set[int] = set()
        for sz, cb in self._size_checkboxes.items():
            if cb.isChecked():
                sizes.add(sz)

        # Parse custom sizes
        custom_txt = self.txt_custom_sizes.text().strip()
        if custom_txt:
            parts = custom_txt.replace(";", ",").replace(" ", ",").split(",")
            for p in parts:
                p = p.strip()
                if p.isdigit():
                    val = int(p)
                    if 5 <= val <= 200000:
                        sizes.add(val)

        return sorted(list(sizes))

    def _run_growth_benchmark(self) -> None:
        """Launches asynchronous background benchmark worker."""
        if self._worker and self._worker.isRunning():
            return

        selected_algos = [
            AlgorithmRegistry.get(k)
            for k, cb in self._algo_checkboxes.items()
            if cb.isChecked()
        ]
        if not selected_algos:
            QMessageBox.warning(self, "No Algorithms", "Please select at least one algorithm to benchmark.")
            return

        sizes = self._get_selected_sizes()
        if not sizes:
            QMessageBox.warning(self, "No Sizes", "Please select at least one input size N.")
            return

        # Warning for O(n^2) on very large sizes
        has_quadratic = any("n²" in a.metadata.avg_case.value for a in selected_algos)
        max_size = max(sizes)
        if has_quadratic and max_size > 10000:
            res = QMessageBox.question(
                self,
                "Large Size Warning",
                f"You have selected O(n²) quadratic algorithms (e.g., Bubble/Insertion/Selection Sort) "
                f"with a dataset size of {max_size:,}.\n\n"
                f"Quadratic sorting on N > 10,000 can require hundreds of millions of operations.\n"
                f"SortLab will safely measure them or cap repetitions.\n\nProceed?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            if res != QMessageBox.StandardButton.Yes:
                return

        dist = self.cmb_dist.currentData() or DistributionType.RANDOM
        reps = self.cmb_reps.currentData() or 3

        # Clear existing data
        self._results.clear()
        self.table.setRowCount(0)
        self.plot_widget.clear()

        # Update UI state
        self.btn_run.setEnabled(False)
        self.btn_cancel.setEnabled(True)
        self.progress_bar.setValue(0)
        self.lbl_progress_status.setText("Initializing benchmark worker...")

        # Initialize background QThread worker
        self._worker = GrowthBenchmarkWorker(
            algorithms=selected_algos,
            sizes=sizes,
            distribution=dist,
            order=SortOrder.ASCENDING,
            repetitions=reps,
            parent=self
        )

        self._worker.progress.connect(self._on_worker_progress)
        self._worker.point_completed.connect(self._on_point_completed)
        self._worker.benchmark_completed.connect(self._on_benchmark_completed)
        self._worker.benchmark_cancelled.connect(self._on_benchmark_cancelled)
        self._worker.benchmark_error.connect(self._on_benchmark_error)

        self._worker.start()

    def _cancel_benchmark(self) -> None:
        """Signals worker to cancel."""
        if self._worker and self._worker.isRunning():
            self.lbl_progress_status.setText("Cancelling benchmark... please wait.")
            self._worker.cancel()

    def _on_worker_progress(self, current: int, total: int, status: str) -> None:
        pct = int((current / max(1, total)) * 100)
        self.progress_bar.setValue(pct)
        self.lbl_progress_status.setText(status)

    def _on_point_completed(self, result: GrowthRunResult) -> None:
        """Appends result to internal list, table, and refreshes plot."""
        self._results.append(result)
        self._add_table_row(result)
        self._refresh_plot()

    def _add_table_row(self, r: GrowthRunResult) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)

        items = [
            r.algorithm_name,
            format_count(r.dataset_size),
            r.distribution,
            str(r.repetitions),
            format_duration(r.mean_time_sec),
            format_duration(r.median_time_sec),
            format_duration(r.min_time_sec),
            format_duration(r.max_time_sec),
            format_duration(r.std_dev_time_sec),
            format_count(int(r.mean_comparisons)),
            format_count(int(r.mean_swaps)),
            format_count(int(r.mean_writes)),
        ]

        for col, text in enumerate(items):
            item = QTableWidgetItem(text)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter if col > 0 else Qt.AlignmentFlag.AlignLeft)
            self.table.setItem(row, col, item)

    def _on_benchmark_completed(self, results: List[GrowthRunResult]) -> None:
        self.btn_run.setEnabled(True)
        self.btn_cancel.setEnabled(False)
        self.progress_bar.setValue(100)
        self.lbl_progress_status.setText(f"Benchmark completed successfully! Total {len(results)} points recorded.")

    def _on_benchmark_cancelled(self) -> None:
        self.btn_run.setEnabled(True)
        self.btn_cancel.setEnabled(False)
        self.lbl_progress_status.setText("Benchmark cancelled by user.")

    def _on_benchmark_error(self, err_msg: str) -> None:
        self.btn_run.setEnabled(True)
        self.btn_cancel.setEnabled(False)
        self.lbl_progress_status.setText(f"Benchmark error: {err_msg}")
        QMessageBox.critical(self, "Benchmark Error", f"An error occurred during benchmarking:\n{err_msg}")

    def _refresh_plot(self) -> None:
        """Redraws PyQtGraph curves for all completed results."""
        self.plot_widget.clear()
        if not self._results:
            return

        metric_key = self.cmb_metric.currentData() or "mean_time"
        use_log = self.cmb_scale.currentData() or False

        self.plot_widget.setLogMode(x=False, y=use_log)

        # Set appropriate Y-axis label
        if "time" in metric_key:
            self.plot_widget.setLabel("left", "Execution Time (µs)", color="#94a3b8")
        else:
            self.plot_widget.setLabel("left", f"Operations ({self.cmb_metric.currentText()})", color="#94a3b8")

        # Group results by algorithm_name
        by_algo: Dict[str, List[GrowthRunResult]] = {}
        for r in self._results:
            by_algo.setdefault(r.algorithm_name, []).append(r)

        # Plot each algorithm with a distinct color
        for i, (algo_name, r_list) in enumerate(by_algo.items()):
            r_list_sorted = sorted(r_list, key=lambda x: x.dataset_size)
            x_vals = np.array([r.dataset_size for r in r_list_sorted], dtype=float)

            if metric_key == "mean_time":
                y_vals = np.array([r.mean_time_sec * 1e6 for r in r_list_sorted], dtype=float)
            elif metric_key == "median_time":
                y_vals = np.array([r.median_time_sec * 1e6 for r in r_list_sorted], dtype=float)
            elif metric_key == "comparisons":
                y_vals = np.array([r.mean_comparisons for r in r_list_sorted], dtype=float)
            elif metric_key == "swaps":
                y_vals = np.array([r.mean_swaps for r in r_list_sorted], dtype=float)
            elif metric_key == "writes":
                y_vals = np.array([r.mean_writes for r in r_list_sorted], dtype=float)
            else:
                y_vals = np.array([r.mean_total_operations for r in r_list_sorted], dtype=float)

            color = ALGO_COLORS[i % len(ALGO_COLORS)]
            pen = pg.mkPen(color=color, width=2.5)

            self.plot_widget.plot(
                x_vals,
                y_vals,
                pen=pen,
                symbol="o",
                symbolSize=7,
                symbolBrush=color,
                name=algo_name
            )

    def _export_to_csv(self) -> None:
        """Exports raw results table to a CSV file."""
        if not self._results:
            QMessageBox.information(self, "No Results", "No benchmark results to export. Run a benchmark first.")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Benchmark Results to CSV",
            "sortlab_complexity_growth_results.csv",
            "CSV Files (*.csv)"
        )
        if not file_path:
            return

        success = GrowthService.export_to_csv(file_path, self._results)
        if success:
            QMessageBox.information(self, "Export Success", f"Results successfully exported to:\n{file_path}")
        else:
            QMessageBox.critical(self, "Export Failed", "Could not export CSV file.")

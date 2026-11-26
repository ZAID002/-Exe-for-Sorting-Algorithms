"""
Performance Metrics Panel widget for SortLab.
Runs high-resolution non-visual benchmark passes via time.perf_counter_ns(),
displays wall-clock execution time, comparison counts, swaps, writes,
recursion depth, and peak memory allocations in an organized dashboard.
"""
from typing import Optional, List
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
)

from sortlab.core.algorithms.base import BaseSortAlgorithm
from sortlab.services.benchmark_service import BenchmarkService, BenchmarkResult
from sortlab.services.dataset_service import DatasetService
from sortlab.ui.widgets.stat_card import StatCard
from sortlab.utils.validators import format_duration, format_count, format_memory


class PerformanceMetricsPanel(QFrame):
    """
    Measures and displays empirical algorithm performance metrics.
    Completely decoupled from visualizer animations to ensure pure execution benchmarking.
    """
    benchmark_completed = Signal(object)  # Emits BenchmarkResult

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setProperty("class", "card")

        self._active_algorithm: Optional[BaseSortAlgorithm] = None
        self._init_ui()

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 14, 16, 14)
        main_layout.setSpacing(12)

        # Header & Action Button
        top_bar = QHBoxLayout()
        lbl_head = QLabel("EMPIRICAL PERFORMANCE & BENCHMARK ANALYZER")
        lbl_head.setProperty("class", "section-title")
        top_bar.addWidget(lbl_head)
        top_bar.addStretch()

        self.btn_run_benchmark = QPushButton("Run High-Res Benchmark ⏱️")
        self.btn_run_benchmark.setProperty("class", "btn-primary")
        self.btn_run_benchmark.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_run_benchmark.clicked.connect(self.run_benchmark)
        top_bar.addWidget(self.btn_run_benchmark)

        main_layout.addLayout(top_bar)

        # Metrics Card Row 1: Time, Comparisons, Swaps, Writes
        grid1 = QGridLayout()
        grid1.setSpacing(12)

        self.card_time = StatCard("Execution Time", "0.00 ns", "time.perf_counter_ns()", "⏱️")
        self.card_comparisons = StatCard("Total Comparisons", "0", "Element pairwise checks", "🔍")
        self.card_swaps = StatCard("Total Swaps", "0", "Explicit element exchanges", "🔄")
        self.card_writes = StatCard("Total Writes / Shifts", "0", "Array cell assignments", "✍️")

        grid1.addWidget(self.card_time, 0, 0)
        grid1.addWidget(self.card_comparisons, 0, 1)
        grid1.addWidget(self.card_swaps, 0, 2)
        grid1.addWidget(self.card_writes, 0, 3)
        main_layout.addLayout(grid1)

        # Metrics Card Row 2: Recursion Depth, Peak Memory, Total Ops, Array Size
        grid2 = QGridLayout()
        grid2.setSpacing(12)

        self.card_recursion = StatCard("Recursion Depth", "0", "Max call stack levels", "🌲")
        self.card_memory = StatCard("Peak Heap Memory", "0 B", "Tracemalloc memory delta", "💾")
        self.card_total_ops = StatCard("Total Operations", "0", "Comparisons + Swaps + Writes", "⚡")
        self.card_dataset_info = StatCard("Tested Dataset", "N = 0", "Current baseline array", "📊")

        grid2.addWidget(self.card_recursion, 0, 0)
        grid2.addWidget(self.card_memory, 0, 1)
        grid2.addWidget(self.card_total_ops, 0, 2)
        grid2.addWidget(self.card_dataset_info, 0, 3)
        main_layout.addLayout(grid2)

        # Comparison Footnote / Methodology Card
        footnote = QFrame()
        footnote.setStyleSheet(
            "background-color: #0f172a; border: 1px solid #1e293b; border-radius: 6px; padding: 8px 12px;"
        )
        fn_layout = QHBoxLayout(footnote)
        fn_layout.setContentsMargins(4, 2, 4, 2)

        self.lbl_footnote = QLabel(
            "ℹ️ Benchmarks execute directly on CPU without UI animation delays. "
            "Timing measures raw algorithm execution isolated from widget painting."
        )
        self.lbl_footnote.setStyleSheet("font-size: 11px; color: #64748b;")
        fn_layout.addWidget(self.lbl_footnote)
        main_layout.addWidget(footnote)

    def set_algorithm(self, algorithm: BaseSortAlgorithm) -> None:
        """Sets the active algorithm to be benchmarked."""
        self._active_algorithm = algorithm
        dataset = DatasetService.instance().current_data
        self.card_dataset_info.set_value(f"N = {len(dataset)}")
        self.card_dataset_info.set_subtext(f"Ready: {algorithm.name}")

    def run_benchmark(self) -> Optional[BenchmarkResult]:
        """Executes a pure, non-visual benchmark run on the current dataset."""
        if not self._active_algorithm:
            return None

        dataset = DatasetService.instance().current_data
        result = BenchmarkService.run_single_benchmark(
            algorithm=self._active_algorithm,
            data=dataset,
            warmup=True
        )

        self._update_display(result)
        self.benchmark_completed.emit(result)
        return result

    def _update_display(self, res: BenchmarkResult) -> None:
        """Updates all metric cards with newly recorded measurements."""
        # 1. Execution time with adaptive formatting
        self.card_time.set_value(format_duration(res.elapsed_time_sec))
        self.card_time.set_subtext(f"{res.elapsed_time_ns:,} ns")

        # 2. Operations
        self.card_comparisons.set_value(format_count(res.comparisons))
        self.card_swaps.set_value(format_count(res.swaps))
        self.card_writes.set_value(format_count(res.writes))

        # 3. Recursion
        if res.max_recursion_depth > 0:
            self.card_recursion.set_value(str(res.max_recursion_depth))
            self.card_recursion.set_subtext(f"Recursive: max depth {res.max_recursion_depth}")
        else:
            self.card_recursion.set_value("N/A")
            self.card_recursion.set_subtext("Iterative algorithm")

        # 4. Memory
        self.card_memory.set_value(format_memory(res.memory_peak_bytes))
        if res.peak_aux_memory_items > 0:
            self.card_memory.set_subtext(f"+{res.peak_aux_memory_items:,} aux items")
        else:
            self.card_memory.set_subtext("O(1) in-place")

        # 5. Total operations and dataset info
        self.card_total_ops.set_value(format_count(res.total_operations))
        self.card_dataset_info.set_value(f"N = {res.dataset_size}")
        self.card_dataset_info.set_subtext(f"{res.distribution} • {res.order.title()}")

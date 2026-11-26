"""
Algorithm Comparison View for SortLab.
Enables side-by-side benchmarking of 2 or more algorithms on identical copies of a dataset.
Features winner identification, interactive comparison tables, and comparative PyQtGraph bar charts.
"""
from typing import Optional, List, Dict
import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QCheckBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QComboBox,
)

from sortlab.ui.views.base_view import BaseView
from sortlab.core.registry import AlgorithmRegistry
from sortlab.services.dataset_service import DatasetService
from sortlab.services.comparison_service import ComparisonService, ComparisonReport
from sortlab.utils.constants import SortOrder
from sortlab.utils.validators import format_duration, format_count


class ComparisonView(BaseView):
    """
    Multi-algorithm fair comparison dashboard.
    Compares 2 or more algorithms on identical copies of the active dataset.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Algorithm Comparison Dashboard",
            subtitle="Benchmark multiple algorithms on identical dataset copies under strictly identical conditions.",
            action_text="Run Fair Comparison ⚖️",
            parent=parent
        )
        self.header.action_clicked.connect(self._run_comparison)

        self._service = DatasetService.instance()
        self._checkboxes: Dict[str, QCheckBox] = {}
        self._init_ui()

    def _init_ui(self) -> None:
        # 1. Algorithm Selection Toolbar
        sel_card = QFrame()
        sel_card.setProperty("class", "card")

        s_layout = QVBoxLayout(sel_card)
        s_layout.setContentsMargins(16, 12, 16, 12)
        s_layout.setSpacing(10)

        lbl_select = QLabel("SELECT ALGORITHMS TO COMPARE (2 OR MORE):")
        lbl_select.setProperty("class", "stat-label")
        s_layout.addWidget(lbl_select)

        # 9 Algorithm Checkboxes in a responsive grid
        cb_grid = QGridLayout()
        cb_grid.setSpacing(10)

        all_algos = AlgorithmRegistry.get_all()
        # Default checked algorithms
        default_checked = {"bubble_sort", "insertion_sort", "merge_sort", "quick_sort"}

        for i, algo in enumerate(all_algos):
            row = i // 5
            col = i % 5

            cb = QCheckBox(algo.name)
            cb.setStyleSheet("font-size: 13px; font-weight: 500; color: #f8fafc;")
            if algo.id.value in default_checked:
                cb.setChecked(True)

            self._checkboxes[algo.id.value] = cb
            cb_grid.addWidget(cb, row, col)

        s_layout.addLayout(cb_grid)

        # Action and sort direction bar
        h_ctrl = QHBoxLayout()
        h_ctrl.setSpacing(12)

        lbl_order = QLabel("DIRECTION:")
        lbl_order.setProperty("class", "stat-label")
        self.cmb_order = QComboBox()
        self.cmb_order.addItem("Ascending (▲)", SortOrder.ASCENDING)
        self.cmb_order.addItem("Descending (▼)", SortOrder.DESCENDING)
        h_ctrl.addWidget(lbl_order)
        h_ctrl.addWidget(self.cmb_order)

        self.btn_select_all = QPushButton("Select All")
        self.btn_select_all.clicked.connect(self._select_all_checkboxes)
        h_ctrl.addWidget(self.btn_select_all)

        self.btn_clear_sel = QPushButton("Deselect All")
        self.btn_clear_sel.clicked.connect(self._clear_all_checkboxes)
        h_ctrl.addWidget(self.btn_clear_sel)

        h_ctrl.addStretch()

        self.btn_run_comp = QPushButton("Execute Fair Comparison ⚖️")
        self.btn_run_comp.setProperty("class", "btn-primary")
        self.btn_run_comp.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_run_comp.clicked.connect(self._run_comparison)
        h_ctrl.addWidget(self.btn_run_comp)

        s_layout.addLayout(h_ctrl)
        self.content_layout.addWidget(sel_card)

        # 2. Winner Announcement Banner Card
        self.winner_card = QFrame()
        self.winner_card.setProperty("class", "card")
        self.winner_card.setStyleSheet(
            "background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e293b, stop:1 #0f172a); "
            "border: 1px solid #f59e0b; border-radius: 10px; padding: 12px 16px;"
        )

        w_layout = QHBoxLayout(self.winner_card)
        w_layout.setContentsMargins(12, 8, 12, 8)

        lbl_trophy = QLabel("🏆")
        lbl_trophy.setStyleSheet("font-size: 32px;")
        w_layout.addWidget(lbl_trophy)

        v_win = QVBoxLayout()
        v_win.setSpacing(2)
        self.lbl_winner_title = QLabel("Comparison Ready")
        self.lbl_winner_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #f8fafc;")
        self.lbl_winner_desc = QLabel("Click 'Execute Fair Comparison' to benchmark selected algorithms on the active dataset.")
        self.lbl_winner_desc.setStyleSheet("font-size: 12px; color: #94a3b8;")
        v_win.addWidget(self.lbl_winner_title)
        v_win.addWidget(self.lbl_winner_desc)
        w_layout.addLayout(v_win)
        w_layout.addStretch()

        self.content_layout.addWidget(self.winner_card)

        # 3. Interactive Comparison Table
        table_card = QFrame()
        table_card.setProperty("class", "card")

        t_layout = QVBoxLayout(table_card)
        t_layout.setContentsMargins(12, 12, 12, 12)

        lbl_t_head = QLabel("EMPIRICAL MEASUREMENTS & THEORETICAL COMPLEXITY")
        lbl_t_head.setProperty("class", "section-title")
        t_layout.addWidget(lbl_t_head)

        self.table = QTableWidget(0, 10)
        self.table.setHorizontalHeaderLabels([
            "Algorithm", "Execution Time", "Comparisons", "Swaps", "Writes", "Total Operations",
            "Best Case", "Avg Case", "Worst Case", "Stability"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setMinimumHeight(240)
        t_layout.addWidget(self.table)

        self.content_layout.addWidget(table_card)

        # 4. Comparative Bar Chart (PyQtGraph)
        chart_card = QFrame()
        chart_card.setProperty("class", "card")
        chart_card.setMinimumHeight(340)

        c_layout = QVBoxLayout(chart_card)
        c_layout.setContentsMargins(12, 12, 12, 12)

        lbl_chart_head = QLabel("COMPARATIVE RUNTIME ANALYSIS (BAR CHART)")
        lbl_chart_head.setProperty("class", "section-title")
        c_layout.addWidget(lbl_chart_head)

        pg.setConfigOption("background", "#0f172a")
        pg.setConfigOption("foreground", "#94a3b8")
        pg.setConfigOption("antialias", True)

        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setLabel("left", "Execution Time (µs)", color="#94a3b8")
        self.plot_widget.showGrid(x=False, y=True, alpha=0.25)
        c_layout.addWidget(self.plot_widget)

        self.content_layout.addWidget(chart_card)

        # 5. Hardware Sensitivity Disclaimer
        lbl_note = QLabel(
            "⚠️ Hardware & Sensitivity Note: Runtimes reflect isolated CPU execution on this system. "
            "Results depend on CPU clock rate, memory architecture, and input characteristics (e.g. duplicate counts and existing order)."
        )
        lbl_note.setWordWrap(True)
        lbl_note.setStyleSheet("font-size: 11px; color: #64748b; margin-top: 6px;")
        self.content_layout.addWidget(lbl_note)

    def _select_all_checkboxes(self) -> None:
        for cb in self._checkboxes.values():
            cb.setChecked(True)

    def _clear_all_checkboxes(self) -> None:
        for cb in self._checkboxes.values():
            cb.setChecked(False)

    def _run_comparison(self) -> None:
        # Collect selected algorithms
        selected_algos = []
        for key, cb in self._checkboxes.items():
            if cb.isChecked():
                selected_algos.append(AlgorithmRegistry.get(key))

        if len(selected_algos) < 1:
            self.lbl_winner_title.setText("No Algorithms Selected")
            self.lbl_winner_desc.setText("Please check at least one algorithm checkbox to execute comparison.")
            return

        order = self.cmb_order.currentData() or SortOrder.ASCENDING
        dataset = self._service.current_data

        # Execute fair comparison via ComparisonService
        report: ComparisonReport = ComparisonService.compare(
            algorithms=selected_algos,
            dataset=dataset,
            order=order
        )

        # 1. Update Winner Card
        self.lbl_winner_title.setText(
            f"🏆 Fastest: {report.fastest.algorithm_name} ({format_duration(report.fastest.elapsed_time_sec)}) "
            f"• ⚡ Most Efficient: {report.most_efficient.algorithm_name} ({format_count(report.most_efficient.total_operations)} ops)"
        )
        self.lbl_winner_desc.setText(
            f"Tested across {len(selected_algos)} algorithms on identical dataset copy (N = {len(dataset)}, {self._service.distribution_name})."
        )

        # 2. Update Table
        self.table.setRowCount(len(report.results))
        for row, res in enumerate(report.results):
            algo = AlgorithmRegistry.get(res.algorithm_id)
            meta = algo.metadata

            is_fastest = (res == report.fastest)
            algo_label = f"⭐ {res.algorithm_name}" if is_fastest else res.algorithm_name

            items = [
                algo_label,
                format_duration(res.elapsed_time_sec),
                format_count(res.comparisons),
                format_count(res.swaps),
                format_count(res.writes),
                format_count(res.total_operations),
                meta.best_case.value,
                meta.avg_case.value,
                meta.worst_case.value,
                "Stable" if meta.is_stable else "Unstable"
            ]

            for col, text in enumerate(items):
                t_item = QTableWidgetItem(text)
                t_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter if col > 0 else Qt.AlignmentFlag.AlignLeft)
                if is_fastest:
                    t_item.setForeground(QColor("#f59e0b"))
                self.table.setItem(row, col, t_item)

        # 3. Update Bar Chart
        self._render_bar_chart(report)

    def _render_bar_chart(self, report: ComparisonReport) -> None:
        self.plot_widget.clear()

        names = [r.algorithm_name for r in report.results]
        y_vals = [r.elapsed_time_sec * 1e6 for r in report.results]  # Microseconds (µs)
        x_vals = list(range(len(names)))

        # Colorful palette for distinct bars
        colors = ["#3b82f6", "#10b981", "#8b5cf6", "#f59e0b", "#ec4899", "#06b6d4", "#e11d48", "#14b8a6", "#6366f1"]

        brushes = [pg.mkBrush(colors[i % len(colors)]) for i in range(len(names))]

        bar_item = pg.BarGraphItem(
            x=x_vals,
            height=y_vals,
            width=0.55,
            brushes=brushes
        )
        self.plot_widget.addItem(bar_item)

        # Set string ticks on X-axis
        ticks = [list(enumerate(names))]
        ax = self.plot_widget.getPlotItem().getAxis("bottom")
        ax.setTicks(ticks)

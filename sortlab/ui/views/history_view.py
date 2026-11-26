"""
Experiment History View for SortLab.
Provides a searchable, filterable interface to inspect past benchmark runs stored in SQLite,
export records to CSV, delete logs, and replay experiments in the Sorting Playground.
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
    QLineEdit,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFileDialog,
    QMessageBox,
)

from sortlab.ui.views.base_view import BaseView
from sortlab.ui.widgets.stat_card import StatCard
from sortlab.database.repository import ExperimentRepository
from sortlab.database.models import ExperimentRecord
from sortlab.services.report_service import ReportService
from sortlab.core.registry import AlgorithmRegistry
from sortlab.utils.validators import format_duration, format_count


class HistoryView(BaseView):
    """
    Experiment History view backed by local SQLite persistence.
    Allows searching, filtering, CSV export, and deep-linking into Playground.
    """
    navigate_requested = Signal(str, str)  # (page_key, algorithm_name)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Experiment History & Benchmark Logs",
            subtitle="Searchable local SQLite database records of sorting runs, memory benchmarks, and operation counts.",
            action_text="Refresh Logs 🔄",
            parent=parent
        )
        self.header.action_clicked.connect(self._load_records)

        self._repo = ExperimentRepository()
        self._current_records: List[ExperimentRecord] = []

        self._build_ui()
        self._load_records()

    def _build_ui(self) -> None:
        # 1. Summary Stat Cards Grid
        self.grid = QGridLayout()
        self.grid.setSpacing(14)

        self.c1 = StatCard("Total Runs", "0", "Persisted in SQLite", "📊")
        self.c2 = StatCard("Fastest Algorithm", "N/A", "Recorded runtime", "⚡")
        self.c3 = StatCard("Average Runtime", "0.00 ms", "Across all runs", "⏱️")
        self.c4 = StatCard("Verification Rate", "100.0%", "Mathematically verified", "✔")

        self.grid.addWidget(self.c1, 0, 0)
        self.grid.addWidget(self.c2, 0, 1)
        self.grid.addWidget(self.c3, 0, 2)
        self.grid.addWidget(self.c4, 0, 3)
        self.content_layout.addLayout(self.grid)

        # 2. Filter & Search Toolbar Card
        search_card = QFrame()
        search_card.setProperty("class", "card")

        s_layout = QHBoxLayout(search_card)
        s_layout.setContentsMargins(16, 10, 16, 10)
        s_layout.setSpacing(12)

        lbl = QLabel("SEARCH:")
        lbl.setProperty("class", "stat-label")
        s_layout.addWidget(lbl)

        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Filter by algorithm name, pattern, order, or notes...")
        self.txt_search.textChanged.connect(self._on_search_changed)
        s_layout.addWidget(self.txt_search)

        lbl_algo = QLabel("ALGORITHM:")
        lbl_algo.setProperty("class", "stat-label")
        s_layout.addWidget(lbl_algo)

        self.cmb_filter_algo = QComboBox()
        self.cmb_filter_algo.addItem("All Algorithms")
        for algo in AlgorithmRegistry.get_all():
            self.cmb_filter_algo.addItem(algo.name)
        self.cmb_filter_algo.currentIndexChanged.connect(self._on_search_changed)
        s_layout.addWidget(self.cmb_filter_algo)

        s_layout.addStretch()

        self.btn_replay = QPushButton("🚀  Replay in Playground")
        self.btn_replay.setProperty("class", "btn-primary")
        self.btn_replay.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_replay.clicked.connect(self._replay_selected)
        s_layout.addWidget(self.btn_replay)

        self.btn_export_csv = QPushButton("📊  Export CSV")
        self.btn_export_csv.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_export_csv.clicked.connect(self._export_to_csv)
        s_layout.addWidget(self.btn_export_csv)

        self.btn_delete_sel = QPushButton("❌  Delete")
        self.btn_delete_sel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_delete_sel.clicked.connect(self._delete_selected)
        s_layout.addWidget(self.btn_delete_sel)

        self.btn_clear_all = QPushButton("🗑️  Clear All")
        self.btn_clear_all.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear_all.clicked.connect(self._clear_all_records)
        s_layout.addWidget(self.btn_clear_all)

        self.content_layout.addWidget(search_card)

        # 3. History Data Table Card
        table_card = QFrame()
        table_card.setProperty("class", "card")

        t_layout = QVBoxLayout(table_card)
        t_layout.setContentsMargins(12, 12, 12, 12)

        self.table = QTableWidget(0, 11)
        self.table.setHorizontalHeaderLabels([
            "ID", "Timestamp", "Algorithm", "Size (N)", "Pattern", "Order",
            "Execution Time", "Comparisons", "Swaps", "Writes", "Verified"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        self.table.setMinimumHeight(380)

        t_layout.addWidget(self.table)
        self.content_layout.addWidget(table_card)

    def _load_records(self) -> None:
        """Reloads records from SQLite and updates stat cards and table."""
        self._current_records = self._repo.get_all(limit=500)
        self._render_table(self._current_records)
        self._update_stats()

    def _update_stats(self) -> None:
        summary = self._repo.get_summary()
        self.c1.update_value(format_count(summary["total"]))
        self.c2.update_value(summary["fastest_algo"], f"Min: {format_duration(summary['min_time_sec'])}")
        self.c3.update_value(format_duration(summary["avg_time_sec"]))
        self.c4.update_value(f"{summary['verified_pct']:.1f}%")

    def _render_table(self, records: List[ExperimentRecord]) -> None:
        self.table.setRowCount(len(records))
        for row, r in enumerate(records):
            items = [
                str(r.id),
                r.timestamp,
                r.algorithm_name,
                f"{r.dataset_size:,}",
                r.dataset_type,
                r.sorting_order,
                format_duration(r.execution_time_sec),
                format_count(r.comparisons),
                format_count(r.swaps),
                format_count(r.writes),
                "✔ Verified" if r.is_verified_correct else "✖ Unverified",
            ]

            for col, text in enumerate(items):
                item = QTableWidgetItem(text)
                if col in (0, 1, 3, 4, 5, 6, 7, 8, 9, 10):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                else:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft)
                self.table.setItem(row, col, item)

    def _on_search_changed(self) -> None:
        query = self.txt_search.text().strip()
        algo = self.cmb_filter_algo.currentText()
        filtered = self._repo.search(query_text=query, algorithm_name=algo)
        self._current_records = filtered
        self._render_table(filtered)

    def _replay_selected(self) -> None:
        """Navigates to playground with selected algorithm."""
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.information(self, "Select Run", "Please select an experiment row to replay in Playground.")
            return

        row = selected_rows[0].row()
        if row < len(self._current_records):
            record = self._current_records[row]
            self.navigate_requested.emit("playground", record.algorithm_name)

    def _delete_selected(self) -> None:
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.information(self, "Select Run", "Please select at least one row to delete.")
            return

        for index in sorted(selected_rows, key=lambda x: x.row(), reverse=True):
            row = index.row()
            if row < len(self._current_records):
                record = self._current_records[row]
                if record.id:
                    self._repo.delete_by_id(record.id)

        self._load_records()

    def _clear_all_records(self) -> None:
        if self._repo.count() == 0:
            return

        confirm = QMessageBox.question(
            self,
            "Clear History",
            "Are you sure you want to delete all experiment history from the SQLite database?\nThis action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            self._repo.clear_all()
            self._load_records()

    def _export_to_csv(self) -> None:
        if not self._current_records:
            QMessageBox.information(self, "No Records", "No experiment records available to export.")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Experiment History to CSV",
            "sortlab_experiment_history.csv",
            "CSV Files (*.csv)"
        )
        if not file_path:
            return

        success = ReportService.export_to_csv(file_path, self._current_records)
        if success:
            QMessageBox.information(self, "Export Success", f"History exported successfully to:\n{file_path}")
        else:
            QMessageBox.critical(self, "Export Failed", "Could not export CSV file.")

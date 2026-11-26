"""
Performance Reports View for SortLab.
Generates academic-grade PDF reports (via ReportLab) with embedded comparison charts,
operations tables, theoretical complexity specifications, and tabular CSV exports.
"""
import os
from typing import Optional, List
from datetime import datetime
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
    QLineEdit,
    QComboBox,
    QFileDialog,
    QMessageBox,
)

from sortlab.ui.views.base_view import BaseView
from sortlab.services.report_service import ReportService
from sortlab.database.repository import ExperimentRepository
from sortlab.database.models import ExperimentRecord
from sortlab.core.registry import AlgorithmRegistry
from sortlab.services.dataset_service import DatasetService
from sortlab.services.benchmark_service import BenchmarkService
from sortlab.utils.constants import SortOrder


class ReportsView(BaseView):
    """
    Performance Reports & Academic Export View.
    Configures and produces publication-grade PDF summaries and CSV exports.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Performance Reports & Publication Export",
            subtitle="Generate publication-grade PDF summaries (via ReportLab) and tabular CSV datasets.",
            action_text="Generate PDF Report 📑",
            parent=parent
        )
        self.header.action_clicked.connect(self._generate_pdf_report)

        self._repo = ExperimentRepository()
        self._build_ui()

    def _build_ui(self) -> None:
        # 1. Configuration Card
        cfg_card = QFrame()
        cfg_card.setProperty("class", "card")

        c_layout = QVBoxLayout(cfg_card)
        c_layout.setContentsMargins(18, 16, 18, 16)
        c_layout.setSpacing(14)

        lbl_head = QLabel("REPORT SPECIFICATION & METADATA")
        lbl_head.setProperty("class", "section-title")
        c_layout.addWidget(lbl_head)

        # Meta Fields Grid
        g_meta = QGridLayout()
        g_meta.setSpacing(12)

        lbl_t = QLabel("REPORT TITLE:")
        lbl_t.setProperty("class", "stat-label")
        self.txt_title = QLineEdit("SortLab – Sorting Algorithm Performance & Analysis Report")
        g_meta.addWidget(lbl_t, 0, 0)
        g_meta.addWidget(self.txt_title, 0, 1)

        lbl_a = QLabel("AUTHOR / RESEARCHER:")
        lbl_a.setProperty("class", "stat-label")
        self.txt_author = QLineEdit("Analysis of Algorithms (AOA) Student")
        g_meta.addWidget(lbl_a, 1, 0)
        g_meta.addWidget(self.txt_author, 1, 1)

        lbl_src = QLabel("DATA SOURCE:")
        lbl_src.setProperty("class", "stat-label")
        self.cmb_source = QComboBox()
        self.cmb_source.addItem("Recent SQLite Experiment History (All Logged Runs)", "history")
        self.cmb_source.addItem("Fresh Benchmark on Current Active Dataset (All 9 Algorithms)", "fresh")
        g_meta.addWidget(lbl_src, 2, 0)
        g_meta.addWidget(self.cmb_source, 2, 1)

        c_layout.addLayout(g_meta)

        # Divider
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #334155; margin: 4px 0;")
        c_layout.addWidget(sep)

        # Inclusion Checkboxes
        lbl_inc = QLabel("REPORT SECTIONS TO INCLUDE:")
        lbl_inc.setProperty("class", "stat-label")
        c_layout.addWidget(lbl_inc)

        self.chk_include_charts = QCheckBox("Include High-Resolution Performance & Operations Comparison Charts (Matplotlib)")
        self.chk_include_charts.setStyleSheet("font-size: 13px; color: #cbd5e1;")
        self.chk_include_charts.setChecked(True)
        c_layout.addWidget(self.chk_include_charts)

        self.chk_include_tabular = QCheckBox("Include Comprehensive Tabular Results (Comparisons, Swaps, Writes, Runtimes)")
        self.chk_include_tabular.setStyleSheet("font-size: 13px; color: #cbd5e1;")
        self.chk_include_tabular.setChecked(True)
        c_layout.addWidget(self.chk_include_tabular)

        self.chk_include_theoretical = QCheckBox("Include Theoretical Asymptotic Complexity & Architecture Specifications")
        self.chk_include_theoretical.setStyleSheet("font-size: 13px; color: #cbd5e1;")
        self.chk_include_theoretical.setChecked(True)
        c_layout.addWidget(self.chk_include_theoretical)

        # Action Buttons Row
        b_row = QHBoxLayout()
        b_row.setSpacing(12)

        self.btn_pdf = QPushButton("📑  Generate PDF Report (ReportLab)")
        self.btn_pdf.setProperty("class", "btn-primary")
        self.btn_pdf.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pdf.clicked.connect(self._generate_pdf_report)
        b_row.addWidget(self.btn_pdf)

        self.btn_csv = QPushButton("📊  Export Raw Data to CSV")
        self.btn_csv.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_csv.clicked.connect(self._export_csv)
        b_row.addWidget(self.btn_csv)

        b_row.addStretch()
        c_layout.addLayout(b_row)

        self.content_layout.addWidget(cfg_card)

        # 2. Status & Preview Card
        self.status_card = QFrame()
        self.status_card.setProperty("class", "card")
        st_layout = QVBoxLayout(self.status_card)
        st_layout.setContentsMargins(16, 14, 16, 14)
        st_layout.setSpacing(8)

        lbl_st = QLabel("REPORT GENERATION LOG")
        lbl_st.setProperty("class", "section-title")
        st_layout.addWidget(lbl_st)

        self.lbl_status_desc = QLabel("Ready to generate reports. Choose a data source above and click 'Generate PDF Report'.")
        self.lbl_status_desc.setWordWrap(True)
        self.lbl_status_desc.setStyleSheet("font-size: 12px; color: #94a3b8; font-family: Consolas, monospace;")
        st_layout.addWidget(self.lbl_status_desc)

        self.content_layout.addWidget(self.status_card)

    def _get_target_records(self) -> List[ExperimentRecord]:
        """Gathers records either from SQLite history or by executing fresh benchmarks."""
        source_type = self.cmb_source.currentData()

        if source_type == "history":
            records = self._repo.get_all(limit=100)
            if not records:
                # If no records in DB yet, automatically run fresh benchmark
                return self._run_fresh_benchmark_records()
            return records
        else:
            return self._run_fresh_benchmark_records()

    def _run_fresh_benchmark_records(self) -> List[ExperimentRecord]:
        """Runs fresh benchmark across all 9 algorithms on current dataset."""
        ds = DatasetService.instance()
        data = ds.current_data
        records: List[ExperimentRecord] = []
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for algo in AlgorithmRegistry.get_all():
            res = BenchmarkService.run_single_benchmark(algo, data, order=SortOrder.ASCENDING)
            rec = ExperimentRecord(
                timestamp=now_str,
                algorithm_id=algo.id.value,
                algorithm_name=algo.name,
                dataset_size=len(data),
                dataset_type=ds.distribution_name,
                sorting_order="Ascending",
                execution_time_sec=res.elapsed_time_sec,
                comparisons=res.comparisons,
                swaps=res.swaps,
                writes=res.writes,
                theoretical_complexity=algo.metadata.avg_case.value,
                space_complexity=algo.metadata.space_complexity.value,
                is_verified_correct=True,
                notes="Generated via Fresh Benchmark"
            )
            # Persist to database as well
            self._repo.insert(rec)
            records.append(rec)

        return records

    def _generate_pdf_report(self) -> None:
        """Executes ReportLab PDF compilation and saves file."""
        default_filename = f"SortLab_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save PDF Performance Report",
            default_filename,
            "PDF Files (*.pdf)"
        )
        if not file_path:
            return

        self.lbl_status_desc.setText(f"Gathering benchmark records and compiling PDF to:\n{file_path} ...")

        records = self._get_target_records()
        if not records:
            QMessageBox.warning(self, "No Records", "Could not acquire experiment records for report.")
            return

        success = ReportService.generate_pdf_report(
            filepath=file_path,
            records=records,
            title=self.txt_title.text().strip(),
            author=self.txt_author.text().strip(),
            include_chart=self.chk_include_charts.isChecked(),
            include_theoretical_table=self.chk_include_theoretical.isChecked()
        )

        if success:
            file_size_kb = round(os.path.getsize(file_path) / 1024, 1)
            self.lbl_status_desc.setText(
                f"✔ PDF Report generated successfully!\n"
                f"File: {file_path}\n"
                f"Size: {file_size_kb} KB\n"
                f"Evaluated Runs: {len(records)} records\n"
                f"Embedded Charts: {'Included' if self.chk_include_charts.isChecked() else 'Excluded'}\n"
                f"Theoretical Specs: {'Included' if self.chk_include_theoretical.isChecked() else 'Excluded'}"
            )
            QMessageBox.information(
                self,
                "Report Generated",
                f"Publication-grade PDF report successfully compiled with ReportLab!\n\nSaved to:\n{file_path} ({file_size_kb} KB)"
            )
        else:
            self.lbl_status_desc.setText(f"✖ Failed to generate PDF report at: {file_path}")
            QMessageBox.critical(self, "Generation Failed", "Could not compile PDF report. Check application logs.")

    def _export_csv(self) -> None:
        """Exports benchmark records to CSV."""
        default_filename = f"SortLab_Benchmark_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Benchmark Results to CSV",
            default_filename,
            "CSV Files (*.csv)"
        )
        if not file_path:
            return

        records = self._get_target_records()
        success = ReportService.export_to_csv(file_path, records)

        if success:
            self.lbl_status_desc.setText(f"✔ CSV Export successful! Saved {len(records)} records to:\n{file_path}")
            QMessageBox.information(self, "Export Success", f"Exported {len(records)} experiment records to CSV:\n{file_path}")
        else:
            QMessageBox.critical(self, "Export Failed", "Could not export CSV file.")

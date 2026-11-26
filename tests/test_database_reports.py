"""
Unit tests for SortLab Phase 9: Reports and Experiment History.
Tests SQLite persistence (DatabaseConnection, ExperimentRepository),
ReportLab PDF and CSV generation (ReportService), and UI views (HistoryView, ReportsView).
"""
import os
import tempfile
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from sortlab.database.connection import DatabaseConnection
from sortlab.database.models import ExperimentRecord
from sortlab.database.repository import ExperimentRepository
from sortlab.services.report_service import ReportService
from sortlab.ui.views.history_view import HistoryView
from sortlab.ui.views.reports_view import ReportsView


@pytest.fixture
def mem_db():
    """Provides an isolated in-memory SQLite database connection."""
    conn = DatabaseConnection(":memory:")
    repo = ExperimentRepository(conn)
    return repo


@pytest.fixture
def sample_records():
    return [
        ExperimentRecord(
            timestamp="2026-11-20 20:00:00",
            algorithm_id="quick_sort",
            algorithm_name="Quick Sort",
            dataset_size=1000,
            dataset_type="Random",
            sorting_order="Ascending",
            execution_time_sec=0.00125,
            comparisons=10450,
            swaps=3210,
            writes=6420,
            theoretical_complexity="O(n log n)",
            space_complexity="O(log n)",
            is_verified_correct=True,
            notes="Standard run"
        ),
        ExperimentRecord(
            timestamp="2026-11-20 20:05:00",
            algorithm_id="bubble_sort",
            algorithm_name="Bubble Sort",
            dataset_size=500,
            dataset_type="Reversed",
            sorting_order="Ascending",
            execution_time_sec=0.03500,
            comparisons=124750,
            swaps=124750,
            writes=249500,
            theoretical_complexity="O(n²)",
            space_complexity="O(1)",
            is_verified_correct=True,
            notes="Worst-case test"
        ),
        ExperimentRecord(
            timestamp="2026-11-20 20:10:00",
            algorithm_id="merge_sort",
            algorithm_name="Merge Sort",
            dataset_size=1000,
            dataset_type="Random",
            sorting_order="Ascending",
            execution_time_sec=0.00210,
            comparisons=8700,
            swaps=0,
            writes=9980,
            theoretical_complexity="O(n log n)",
            space_complexity="O(n)",
            is_verified_correct=True,
            notes="Divide and conquer test"
        ),
    ]


class TestDatabasePersistence:
    """Tests SQLite connection and CRUD repository operations."""

    def test_insert_and_get_by_id(self, mem_db, sample_records):
        rec = sample_records[0]
        rec_id = mem_db.insert(rec)
        assert rec_id > 0

        fetched = mem_db.get_by_id(rec_id)
        assert fetched is not None
        assert fetched.id == rec_id
        assert fetched.algorithm_name == "Quick Sort"
        assert fetched.dataset_size == 1000
        assert fetched.comparisons == 10450
        assert fetched.is_verified_correct is True

    def test_insert_batch_and_get_all(self, mem_db, sample_records):
        inserted_count = mem_db.insert_batch(sample_records)
        assert inserted_count == 3
        assert mem_db.count() == 3

        all_records = mem_db.get_all(limit=10)
        assert len(all_records) == 3

    def test_search_and_filtering(self, mem_db, sample_records):
        mem_db.insert_batch(sample_records)

        # Filter by algorithm name
        bubble_runs = mem_db.search(algorithm_name="Bubble Sort")
        assert len(bubble_runs) == 1
        assert bubble_runs[0].algorithm_name == "Bubble Sort"

        # Search by text query
        reversed_runs = mem_db.search(query_text="Reversed")
        assert len(reversed_runs) == 1
        assert reversed_runs[0].dataset_type == "Reversed"

    def test_delete_and_clear_all(self, mem_db, sample_records):
        mem_db.insert_batch(sample_records)
        all_recs = mem_db.get_all()

        # Delete first record
        success = mem_db.delete_by_id(all_recs[0].id)
        assert success is True
        assert mem_db.count() == 2

        # Clear remaining
        cleared = mem_db.clear_all()
        assert cleared == 2
        assert mem_db.count() == 0

    def test_summary_statistics(self, mem_db, sample_records):
        mem_db.insert_batch(sample_records)
        stats = mem_db.get_summary()

        assert stats["total"] == 3
        assert stats["fastest_algo"] == "Quick Sort"
        assert stats["avg_time_sec"] > 0
        assert stats["verified_pct"] == 100.0


class TestReportGeneration:
    """Tests ReportLab PDF report generation and CSV export."""

    def test_generate_pdf_report(self, sample_records):
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
            pdf_path = tf.name

        try:
            success = ReportService.generate_pdf_report(
                filepath=pdf_path,
                records=sample_records,
                title="Test AOA SortLab Report",
                author="Test Suite",
                include_chart=True,
                include_theoretical_table=True
            )

            assert success is True
            assert os.path.exists(pdf_path)
            # Valid PDF should be non-trivial in size (typically > 5 KB with embedded chart)
            file_size = os.path.getsize(pdf_path)
            assert file_size > 5000

        finally:
            if os.path.exists(pdf_path):
                os.remove(pdf_path)

    def test_export_to_csv(self, sample_records):
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tf:
            csv_path = tf.name

        try:
            success = ReportService.export_to_csv(csv_path, sample_records)
            assert success is True
            assert os.path.exists(csv_path)

            with open(csv_path, "r", encoding="utf-8") as f:
                content = f.read()
                assert "Quick Sort" in content
                assert "Bubble Sort" in content
                assert "Merge Sort" in content
                assert "Theoretical_Complexity" in content

        finally:
            if os.path.exists(csv_path):
                os.remove(csv_path)


class TestPhase9UIViews:
    """UI smoke tests for HistoryView and ReportsView."""

    def test_history_view_lifecycle(self, qtbot, sample_records):
        view = HistoryView()
        qtbot.addWidget(view)

        # Insert sample records into active repo
        view._repo.insert_batch(sample_records)
        view._load_records()

        assert view.table.rowCount() >= 3
        assert view.c1.lbl_value.text() != "0"

        # Search filter
        view.txt_search.setText("Bubble")
        view._on_search_changed()
        assert view.table.rowCount() >= 1
        for r in range(view.table.rowCount()):
            assert "Bubble" in view.table.item(r, 2).text()

        # Clear filter
        view.txt_search.setText("")
        view._on_search_changed()
        assert view.table.rowCount() >= 3

    def test_reports_view_lifecycle(self, qtbot):
        view = ReportsView()
        qtbot.addWidget(view)

        # Test gathering target records
        records = view._get_target_records()
        assert len(records) > 0
        assert "Report Specification" in view.txt_title.text() or "SortLab" in view.txt_title.text()

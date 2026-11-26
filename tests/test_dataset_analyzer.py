"""
Unit tests for SortLab Phase 7: Dataset Analysis and Complexity Growth Graphs.
Tests DatasetAnalyzer, GrowthService, GrowthBenchmarkWorker, DatasetView, and ComplexityView.
"""
import os
import tempfile
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from sortlab.core.dataset_analyzer import DatasetAnalyzer, DatasetProfile
from sortlab.core.registry import AlgorithmRegistry
from sortlab.services.growth_service import GrowthService, GrowthBenchmarkWorker, GrowthRunResult
from sortlab.services.dataset_service import DatasetService
from sortlab.ui.views.dataset_view import DatasetView
from sortlab.ui.views.complexity_view import ComplexityView
from sortlab.utils.constants import DistributionType, SortOrder


class TestDatasetAnalyzer:
    """Tests for DatasetAnalyzer mathematical disorder profiling."""

    def test_empty_dataset(self):
        profile = DatasetAnalyzer.analyze([])
        assert profile.size == 0
        assert profile.inversion_count == 0
        assert profile.sortedness_pct == 100.0
        assert profile.entropy_bits == 0.0

    def test_already_sorted_dataset(self):
        data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        profile = DatasetAnalyzer.analyze(data)
        assert profile.size == 10
        assert profile.inversion_count == 0
        assert profile.sortedness_pct == 100.0
        assert profile.is_sorted_asc is True
        assert profile.is_sorted_desc is False

    def test_reversed_dataset(self):
        data = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
        profile = DatasetAnalyzer.analyze(data)
        assert profile.size == 10
        assert profile.inversion_count == 45  # 10*9/2 = 45
        assert profile.sortedness_pct == 0.0
        assert profile.is_sorted_asc is False
        assert profile.is_sorted_desc is True

    def test_duplicate_heavy_dataset(self):
        data = [5, 5, 5, 2, 2, 7, 7, 7, 7, 5]
        profile = DatasetAnalyzer.analyze(data)
        assert profile.size == 10
        assert profile.unique_count == 3
        assert profile.duplicate_count == 7
        assert profile.mode_val in [5, 7]
        assert profile.mode_frequency in [4, 4]

    def test_histogram_and_dispersion(self):
        data = [10, -5, 20, 15, 30, -5, 10, 20, 25]
        bins, counts = DatasetAnalyzer.get_histogram_bins(data, num_bins=10)
        assert len(bins) > 0
        assert len(counts) == len(bins)
        assert sum(counts) == len(data)

        indices, values = DatasetAnalyzer.get_dispersion_points(data, max_samples=5)
        assert len(indices) <= 5
        assert len(values) == len(indices)


class TestGrowthService:
    """Tests for GrowthService and GrowthBenchmarkWorker."""

    def test_growth_run_result_and_csv_export(self):
        res = GrowthRunResult(
            algorithm_id="quick_sort",
            algorithm_name="Quick Sort",
            dataset_size=100,
            distribution="random",
            order="ascending",
            repetitions=3,
            raw_times_sec=[0.0001, 0.00012, 0.00011],
            mean_time_sec=0.00011,
            median_time_sec=0.00011,
            min_time_sec=0.0001,
            max_time_sec=0.00012,
            std_dev_time_sec=0.00001,
            mean_comparisons=650.0,
            mean_swaps=120.0,
            mean_writes=240.0,
            mean_total_operations=890.0,
        )

        row = res.to_csv_row()
        assert len(row) == 15
        assert row[0] == "Quick Sort"

        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tf:
            temp_path = tf.name

        try:
            success = GrowthService.export_to_csv(temp_path, [res])
            assert success is True
            assert os.path.exists(temp_path)
            with open(temp_path, "r", encoding="utf-8") as f:
                content = f.read()
                assert "Quick Sort" in content
                assert "Mean_Time_Sec" in content
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_growth_worker_execution(self, qtbot):
        algos = [AlgorithmRegistry.get("insertion_sort")]
        sizes = [30, 60]

        worker = GrowthBenchmarkWorker(
            algorithms=algos,
            sizes=sizes,
            distribution=DistributionType.RANDOM,
            order=SortOrder.ASCENDING,
            repetitions=2
        )

        results = []
        worker.point_completed.connect(lambda r: results.append(r))

        with qtbot.waitSignal(worker.benchmark_completed, timeout=10000):
            worker.start()

        assert len(results) == 2
        assert results[0].dataset_size == 30
        assert results[1].dataset_size == 60
        assert results[0].mean_time_sec > 0
        assert results[0].mean_comparisons > 0


class TestPhase7UIViews:
    """UI smoke tests for DatasetView and ComplexityView."""

    def test_dataset_view_generation_and_export(self, qtbot):
        view = DatasetView()
        qtbot.addWidget(view)

        view.spin_size.setValue(50)
        view.cmb_dist.setCurrentIndex(1)  # Nearly Sorted
        view._generate_and_analyze()

        assert view._current_profile is not None
        assert view._current_profile.size == 50
        assert view._current_profile.sortedness_pct > 0
        assert view.c1.lbl_value.text() == "50"

    def test_complexity_view_lifecycle(self, qtbot):
        view = ComplexityView()
        qtbot.addWidget(view)

        # Test selecting preset O(n²) vs O(n log n)
        view._select_preset_comparison()
        checked_keys = [k for k, cb in view._algo_checkboxes.items() if cb.isChecked()]
        assert "quick_sort" in checked_keys
        assert "bubble_sort" in checked_keys

        # Test sizes extraction
        view.txt_custom_sizes.setText("250, 750")
        sizes = view._get_selected_sizes()
        assert 250 in sizes
        assert 750 in sizes
        assert 100 in sizes

        # Test metric and scale switches
        view.cmb_metric.setCurrentIndex(2)  # Comparisons
        view.cmb_scale.setCurrentIndex(1)   # Log scale
        view._refresh_plot()

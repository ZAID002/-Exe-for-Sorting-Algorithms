"""
Unit tests for SortLab Phase 6: Algorithm Comparison and Sorting Race.
Validates ComparisonService, RaceController, ComparisonView, and RaceView.
"""
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from sortlab.core.registry import AlgorithmRegistry
from sortlab.engine.race_controller import RaceController, RaceState, RaceLane
from sortlab.services.comparison_service import ComparisonService, ComparisonReport
from sortlab.services.dataset_service import DatasetService
from sortlab.ui.views.comparison_view import ComparisonView
from sortlab.ui.views.race_view import RaceView, RaceLaneWidget
from sortlab.ui.widgets.visualizer_canvas import VisualizerCanvas
from sortlab.utils.constants import SortOrder


@pytest.fixture
def sample_dataset():
    return [42, 17, -5, 88, 3, 17, 0, -12, 55, 23]


class TestComparisonService:
    """Tests for ComparisonService multi-algorithm benchmarking."""

    def test_compare_multiple_algorithms(self, sample_dataset):
        algos = [
            AlgorithmRegistry.get("bubble_sort"),
            AlgorithmRegistry.get("insertion_sort"),
            AlgorithmRegistry.get("quick_sort"),
        ]

        report = ComparisonService.compare(algos, sample_dataset, SortOrder.ASCENDING)

        assert isinstance(report, ComparisonReport)
        assert len(report.results) == 3
        assert report.fastest is not None
        assert report.most_efficient is not None
        assert report.hardware_note != ""

        # Validate results structure
        for res in report.results:
            assert res.elapsed_time_sec >= 0
            assert res.comparisons >= 0
            assert res.total_operations >= 0

        # Validate serialization
        d = report.to_dict()
        assert "results" in d
        assert "fastest" in d
        assert "most_efficient" in d
        assert "hardware_note" in d

    def test_compare_descending_order(self, sample_dataset):
        algos = [
            AlgorithmRegistry.get("selection_sort"),
            AlgorithmRegistry.get("merge_sort"),
        ]
        report = ComparisonService.compare(algos, sample_dataset, SortOrder.DESCENDING)
        assert len(report.results) == 2
        assert report.fastest.algorithm_name in ["Selection Sort", "Merge Sort"]

    def test_compare_empty_raises_error(self, sample_dataset):
        with pytest.raises(ValueError):
            ComparisonService.compare([], sample_dataset)


class TestRaceController:
    """Tests for synchronized multi-lane RaceController."""

    def test_race_controller_setup_and_steps(self, qtbot, sample_dataset):
        controller = RaceController()

        algos = [
            AlgorithmRegistry.get("quick_sort"),
            AlgorithmRegistry.get("bubble_sort"),
        ]
        canvases = [
            VisualizerCanvas(),
            VisualizerCanvas(),
        ]

        controller.setup_race(algos, canvases, sample_dataset, SortOrder.ASCENDING)
        assert len(controller.lanes) == 2
        assert controller.state == RaceState.READY

        # Step manually
        controller._on_tick()
        for lane in controller.lanes:
            assert lane.steps >= 1

    def test_race_controller_finish_and_rankings(self, qtbot):
        controller = RaceController()
        small_data = [5, 2, 8, 1]

        algos = [
            AlgorithmRegistry.get("quick_sort"),
            AlgorithmRegistry.get("selection_sort"),
        ]
        canvases = [
            VisualizerCanvas(),
            VisualizerCanvas(),
        ]

        controller.setup_race(algos, canvases, small_data, SortOrder.ASCENDING)
        controller.set_speed_interval(5)

        # Run until finished
        steps = 0
        while controller.state != RaceState.FINISHED and steps < 500:
            controller._on_tick()
            steps += 1

        assert controller.state == RaceState.FINISHED
        for lane in controller.lanes:
            assert lane.is_finished is True
            assert lane.rank in [1, 2]

    def test_race_controller_reset(self, qtbot, sample_dataset):
        controller = RaceController()
        algos = [AlgorithmRegistry.get("insertion_sort")]
        canvases = [VisualizerCanvas()]

        controller.setup_race(algos, canvases, sample_dataset)
        controller._on_tick()
        assert controller.lanes[0].steps > 0

        controller.reset()
        assert controller.state == RaceState.READY
        assert controller.lanes[0].steps == 0
        assert controller.lanes[0].is_finished is False


class TestComparisonAndRaceUI:
    """UI smoke tests for ComparisonView and RaceView."""

    def test_comparison_view_execution(self, qtbot, sample_dataset):
        ds = DatasetService.instance()
        ds.set_custom_data(sample_dataset)

        view = ComparisonView()
        qtbot.addWidget(view)

        # Trigger comparison
        view._run_comparison()

        assert view.table.rowCount() > 0
        assert "🏆" in view.lbl_winner_title.text()

        # Test select all / deselect all
        view._clear_all_checkboxes()
        for cb in view._checkboxes.values():
            assert not cb.isChecked()

        view._select_all_checkboxes()
        for cb in view._checkboxes.values():
            assert cb.isChecked()

    def test_race_view_lifecycle(self, qtbot, sample_dataset):
        ds = DatasetService.instance()
        ds.set_custom_data(sample_dataset)

        view = RaceView()
        qtbot.addWidget(view)

        assert len(view._lane_widgets) == 4
        # Test changing lane count
        view.cmb_lane_count.setCurrentIndex(0)  # 2 competitors
        assert view._controller.state == RaceState.READY
        assert len(view._controller.lanes) == 2

        # Start and pause
        view._on_start_clicked()
        assert view._controller.state == RaceState.RUNNING

        view._controller.pause()
        assert view._controller.state == RaceState.PAUSED

        view._controller.reset()
        assert view._controller.state == RaceState.READY

"""
Automated unit tests for AnimationController and VisualizerCanvas.
Validates step forward, step backward ring-buffer, speed changes,
color code mapping, and full event-stream execution for Bubble Sort,
Insertion Sort, Merge Sort, and all remaining algorithms.
"""
import os
import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtWidgets import QApplication
from sortlab.engine.animation_controller import AnimationController, PlaybackState, SPEED_PRESETS
from sortlab.core.algorithms import (
    BubbleSort,
    InsertionSort,
    MergeSort,
    QuickSort,
    HeapSort,
    ShellSort,
    CountingSort,
    RadixSort,
    SelectionSort,
)
from sortlab.ui.widgets.visualizer_canvas import VisualizerCanvas
from sortlab.utils.constants import SortOrder


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


@pytest.fixture
def controller(qapp):
    return AnimationController()


def test_controller_initial_load(controller):
    data = [40, 10, 30, 20]
    algo = BubbleSort()
    controller.load_algorithm(algo, data, SortOrder.ASCENDING)

    assert controller.state == PlaybackState.STOPPED
    assert controller.current_step == 0
    assert controller.total_steps == 1

    snap = controller.current_snapshot
    assert snap is not None
    assert snap.data == data
    assert snap.comparisons == 0
    assert snap.swaps == 0


def test_step_forward_and_backward_ring_buffer(controller):
    data = [5, 2, 8, 1]
    algo = InsertionSort()
    controller.load_algorithm(algo, data, SortOrder.ASCENDING)

    # Step forward 3 times
    assert controller.step_forward()
    assert controller.step_forward()
    assert controller.step_forward()
    assert controller.current_step == 3
    assert controller.total_steps == 4

    snap_step3 = controller.current_snapshot.clone()

    # Step backward 2 times
    assert controller.step_backward()
    assert controller.current_step == 2
    assert controller.step_backward()
    assert controller.current_step == 1

    # Step forward again back to step 3 from history (no generator call needed)
    assert controller.step_forward()
    assert controller.step_forward()
    assert controller.current_step == 3
    assert controller.current_snapshot.data == snap_step3.data


def test_controller_reset(controller):
    data = [15, 3, 9, 1]
    algo = BubbleSort()
    controller.load_algorithm(algo, data, SortOrder.ASCENDING)

    controller.step_forward()
    controller.step_forward()
    assert controller.current_step == 2

    controller.reset()
    assert controller.current_step == 0
    assert controller.total_steps == 1
    assert controller.current_snapshot.data == data


def test_speed_presets(controller):
    for preset, interval in SPEED_PRESETS.items():
        controller.set_speed_preset(preset)
        assert controller._speed_multiplier == preset
        assert controller._timer_interval_ms == interval


# Test first with Bubble Sort, Insertion Sort, and Merge Sort as required by user
@pytest.mark.parametrize("algo_cls", [BubbleSort, InsertionSort, MergeSort])
def test_visualization_primary_algorithms_complete(controller, algo_cls):
    sample = [42, -10, 15, 0, 88, 3]
    algo = algo_cls()
    controller.load_algorithm(algo, sample, SortOrder.ASCENDING)

    # Step through until exhaustion
    max_steps = 1000
    steps = 0
    while controller.step_forward() and steps < max_steps:
        steps += 1

    assert controller.state == PlaybackState.FINISHED
    final_snap = controller.current_snapshot
    assert final_snap.data == sorted(sample)


# Test with all remaining algorithms
@pytest.mark.parametrize("algo_cls", [QuickSort, HeapSort, ShellSort, CountingSort, RadixSort, SelectionSort])
def test_visualization_remaining_algorithms_complete(controller, algo_cls):
    sample = [33, -5, 12, 0, 77, -20, 50]
    algo = algo_cls()
    controller.load_algorithm(algo, sample, SortOrder.ASCENDING)

    max_steps = 1000
    steps = 0
    while controller.step_forward() and steps < max_steps:
        steps += 1

    assert controller.state == PlaybackState.FINISHED
    final_snap = controller.current_snapshot
    assert final_snap.data == sorted(sample)


def test_visualizer_canvas_instantiation_and_render(qapp):
    canvas = VisualizerCanvas()
    canvas.resize(600, 300)

    # Test with positive and negative numbers
    mixed_data = [-30, 0, 50, -10, 80, 20]
    canvas.set_data(mixed_data)
    assert canvas._data == mixed_data

    # Verify colors
    canvas._highlights[0] = "comparing"
    assert canvas._get_bar_color(0).name() == "#ef4444"  # Red

    canvas._highlights[1] = "swapping"
    assert canvas._get_bar_color(1).name() == "#f59e0b"  # Yellow/Orange

    canvas._highlights[2] = "pivot"
    assert canvas._get_bar_color(2).name() == "#a855f7"  # Purple

    canvas._sorted_indices.add(3)
    assert canvas._get_bar_color(3).name() == "#10b981"  # Green

    assert canvas._get_bar_color(4).name() == "#3b82f6"  # Normal Blue

"""
Unit tests for MetricsTracker and SortMetrics.
"""
import time
from sortlab.core.tracker import MetricsTracker, SortMetrics


def test_tracker_initial_state():
    tracker = MetricsTracker()
    assert tracker.comparisons == 0
    assert tracker.swaps == 0
    assert tracker.writes == 0
    assert tracker.accesses == 0
    assert tracker.max_recursion_depth == 0
    assert tracker.peak_aux_memory_items == 0
    assert tracker.elapsed_seconds == 0.0


def test_tracker_operation_counts():
    tracker = MetricsTracker()
    tracker.count_comparison(3)
    tracker.count_swap(2)
    tracker.count_write(5)
    tracker.count_access(10)

    assert tracker.comparisons == 3
    assert tracker.swaps == 2
    assert tracker.writes == 5
    assert tracker.accesses == 10

    snap = tracker.snapshot()
    assert snap.total_operations == 10  # 3 + 2 + 5
    assert snap.accesses == 10


def test_tracker_recursion_depth():
    tracker = MetricsTracker()
    tracker.enter_recursion()  # depth 1
    tracker.enter_recursion()  # depth 2
    tracker.enter_recursion()  # depth 3
    tracker.exit_recursion()   # depth 2
    tracker.enter_recursion()  # depth 3
    tracker.exit_recursion()   # depth 2
    tracker.exit_recursion()   # depth 1
    tracker.exit_recursion()   # depth 0

    assert tracker.max_recursion_depth == 3


def test_tracker_aux_memory():
    tracker = MetricsTracker()
    tracker.track_aux_memory(20)
    tracker.track_aux_memory(50)
    tracker.track_aux_memory(30)
    assert tracker.peak_aux_memory_items == 50


def test_tracker_timer():
    tracker = MetricsTracker()
    tracker.start_timer()
    time.sleep(0.01)  # 10ms
    elapsed = tracker.stop_timer()

    assert elapsed >= 0.005
    assert tracker.elapsed_seconds == elapsed


def test_tracker_reset():
    tracker = MetricsTracker()
    tracker.count_comparison(10)
    tracker.count_swap(5)
    tracker.track_aux_memory(100)
    tracker.start_timer()
    time.sleep(0.005)
    tracker.stop_timer()

    tracker.reset()
    assert tracker.comparisons == 0
    assert tracker.swaps == 0
    assert tracker.peak_aux_memory_items == 0
    assert tracker.elapsed_seconds == 0.0


def test_sort_metrics_snapshot_immutability():
    snap = SortMetrics(comparisons=10, swaps=4, writes=6, elapsed_time_sec=0.05)
    d = snap.to_dict()
    assert d["comparisons"] == 10
    assert d["total_operations"] == 20
    assert d["elapsed_time_sec"] == 0.05

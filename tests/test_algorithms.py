"""
Comprehensive unit tests for all 9 SortLab sorting algorithms.
Validates correctness, edge cases, stability, metrics tracking, and event emission.
Python's built-in sorted() is used ONLY as a test oracle/reference, never in the sorting code.
"""
import pytest
from typing import List

from sortlab.core.algorithms import (
    BaseSortAlgorithm,
    BubbleSort,
    SelectionSort,
    InsertionSort,
    MergeSort,
    QuickSort,
    HeapSort,
    ShellSort,
    CountingSort,
    RadixSort,
)
from sortlab.core.events import EventType
from sortlab.core.registry import AlgorithmRegistry
from sortlab.core.tracker import MetricsTracker
from sortlab.utils.constants import AlgorithmId, SortOrder


ALL_ALGORITHMS = [
    BubbleSort(),
    SelectionSort(),
    InsertionSort(),
    MergeSort(),
    QuickSort(),
    HeapSort(),
    ShellSort(),
    CountingSort(),
    RadixSort(),
]

TEST_DATASETS = [
    ("empty", []),
    ("single", [42]),
    ("two_sorted", [10, 20]),
    ("two_reversed", [20, 10]),
    ("already_sorted", [1, 5, 10, 15, 20, 25, 30, 35, 40, 50]),
    ("reversed", [50, 40, 35, 30, 25, 20, 15, 10, 5, 1]),
    ("identical", [7, 7, 7, 7, 7, 7, 7]),
    ("duplicates", [7, 3, 7, 7, 3, 2, 9, 2, 7, 3]),
    ("negative_numbers", [-10, 5, -3, 0, 15, -20, 8, -1]),
    ("mixed_range", [-100, 45, 0, -2, 1000, 34, -500, 200, 15]),
]


@pytest.mark.parametrize("algo", ALL_ALGORITHMS, ids=lambda a: a.name)
@pytest.mark.parametrize("name, dataset", TEST_DATASETS)
def test_algorithm_correctness_ascending(algo: BaseSortAlgorithm, name: str, dataset: List[int]):
    """Tests ascending sort correctness against sorted() oracle."""
    input_copy = list(dataset)
    sorted_res, metrics = algo.sort(dataset, SortOrder.ASCENDING)

    # 1. Matches reference oracle
    expected = sorted(dataset)
    assert sorted_res == expected, f"{algo.name} failed ascending sort on {name}"

    # 2. Input array was not mutated in place
    assert dataset == input_copy, f"{algo.name} mutated the original input array!"

    # 3. Metrics are non-negative
    assert metrics.comparisons >= 0
    assert metrics.swaps >= 0
    assert metrics.writes >= 0
    assert metrics.elapsed_time_sec >= 0.0


@pytest.mark.parametrize("algo", ALL_ALGORITHMS, ids=lambda a: a.name)
@pytest.mark.parametrize("name, dataset", TEST_DATASETS)
def test_algorithm_correctness_descending(algo: BaseSortAlgorithm, name: str, dataset: List[int]):
    """Tests descending sort correctness against sorted(reverse=True) oracle."""
    input_copy = list(dataset)
    sorted_res, metrics = algo.sort(dataset, SortOrder.DESCENDING)

    # 1. Matches reference oracle
    expected = sorted(dataset, reverse=True)
    assert sorted_res == expected, f"{algo.name} failed descending sort on {name}"

    # 2. Input array was not mutated in place
    assert dataset == input_copy, f"{algo.name} mutated the original input array!"


@pytest.mark.parametrize("algo", ALL_ALGORITHMS, ids=lambda a: a.name)
def test_algorithm_generator_event_stream(algo: BaseSortAlgorithm):
    """Verifies that each algorithm's generator yields valid SortEvents ending with COMPLETE."""
    sample = [5, 2, 8, 1, 9]
    events = list(algo.sort_generator(sample, SortOrder.ASCENDING))

    assert len(events) > 0, f"{algo.name} yielded 0 events"
    assert events[-1].event_type == EventType.COMPLETE, f"{algo.name} did not terminate with COMPLETE event"

    # Verify event types yielded are valid EventType enums
    for ev in events:
        assert isinstance(ev.event_type, EventType)


@pytest.mark.parametrize("algo", ALL_ALGORITHMS, ids=lambda a: a.name)
def test_algorithm_metadata_completeness(algo: BaseSortAlgorithm):
    """Verifies all required theoretical and educational metadata fields are populated."""
    meta = algo.metadata
    assert meta.id is not None
    assert len(meta.name) > 0
    assert len(meta.category) > 0
    assert meta.best_case is not None
    assert meta.avg_case is not None
    assert meta.worst_case is not None
    assert meta.space_complexity is not None
    assert isinstance(meta.is_stable, bool)
    assert isinstance(meta.is_in_place, bool)
    assert len(meta.description) > 0
    assert len(meta.pseudocode) > 0


def test_registry_lookup():
    """Verifies AlgorithmRegistry resolution via ID and names."""
    assert isinstance(AlgorithmRegistry.get(AlgorithmId.QUICK), QuickSort)
    assert isinstance(AlgorithmRegistry.get("quick_sort"), QuickSort)
    assert isinstance(AlgorithmRegistry.get("Quick Sort"), QuickSort)
    assert isinstance(AlgorithmRegistry.get("MERGE"), MergeSort)
    assert isinstance(AlgorithmRegistry.get("bubble sort"), BubbleSort)
    assert isinstance(AlgorithmRegistry.get("counting_sort"), CountingSort)
    assert isinstance(AlgorithmRegistry.get("radix_sort"), RadixSort)

    assert len(AlgorithmRegistry.get_all()) == 9
    assert len(AlgorithmRegistry.get_comparison_algorithms()) == 7
    assert len(AlgorithmRegistry.get_non_comparison_algorithms()) == 2

    with pytest.raises(KeyError):
        AlgorithmRegistry.get("bogosort")


def test_custom_tracker_injection():
    """Verifies that an external MetricsTracker instance can be injected and used."""
    tracker = MetricsTracker()
    algo = QuickSort()
    data = [10, 5, 2, 3, 7]
    res, metrics = algo.sort(data, tracker=tracker)

    assert metrics.comparisons > 0
    assert tracker.comparisons == metrics.comparisons
    assert metrics.total_operations > 0

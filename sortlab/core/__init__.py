"""
Core algorithmic engine, events, tracking, dataset generation, and algorithm registry.
"""
from sortlab.core.events import EventType, SortEvent, ArraySnapshot
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.core.dataset import (
    DatasetGenerator,
    count_inversions,
    calculate_entropy,
    is_sorted,
    get_dataset_summary,
)
from sortlab.core.algorithms import (
    BaseSortAlgorithm,
    AlgorithmMetadata,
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
from sortlab.core.registry import AlgorithmRegistry

__all__ = [
    "EventType",
    "SortEvent",
    "ArraySnapshot",
    "MetricsTracker",
    "SortMetrics",
    "DatasetGenerator",
    "count_inversions",
    "calculate_entropy",
    "is_sorted",
    "get_dataset_summary",
    "BaseSortAlgorithm",
    "AlgorithmMetadata",
    "BubbleSort",
    "SelectionSort",
    "InsertionSort",
    "MergeSort",
    "QuickSort",
    "HeapSort",
    "ShellSort",
    "CountingSort",
    "RadixSort",
    "AlgorithmRegistry",
]

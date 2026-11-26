"""
Algorithm registry and metadata catalog for SortLab.
Provides dynamic discovery, categorization, and instantiation of sorting algorithms.
"""
from typing import Dict, List, Optional, Union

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
from sortlab.utils.constants import AlgorithmId


class AlgorithmRegistry:
    """Central registry and lookup engine for all SortLab algorithms."""

    _ALGORITHMS: Dict[AlgorithmId, BaseSortAlgorithm] = {
        AlgorithmId.BUBBLE: BubbleSort(),
        AlgorithmId.SELECTION: SelectionSort(),
        AlgorithmId.INSERTION: InsertionSort(),
        AlgorithmId.MERGE: MergeSort(),
        AlgorithmId.QUICK: QuickSort(),
        AlgorithmId.HEAP: HeapSort(),
        AlgorithmId.SHELL: ShellSort(),
        AlgorithmId.COUNTING: CountingSort(),
        AlgorithmId.RADIX: RadixSort(),
    }

    _STRING_LOOKUP: Dict[str, AlgorithmId] = {
        "bubble_sort": AlgorithmId.BUBBLE,
        "bubble": AlgorithmId.BUBBLE,
        "bubble sort": AlgorithmId.BUBBLE,
        "selection_sort": AlgorithmId.SELECTION,
        "selection": AlgorithmId.SELECTION,
        "selection sort": AlgorithmId.SELECTION,
        "insertion_sort": AlgorithmId.INSERTION,
        "insertion": AlgorithmId.INSERTION,
        "insertion sort": AlgorithmId.INSERTION,
        "merge_sort": AlgorithmId.MERGE,
        "merge": AlgorithmId.MERGE,
        "merge sort": AlgorithmId.MERGE,
        "quick_sort": AlgorithmId.QUICK,
        "quick": AlgorithmId.QUICK,
        "quick sort": AlgorithmId.QUICK,
        "heap_sort": AlgorithmId.HEAP,
        "heap": AlgorithmId.HEAP,
        "heap sort": AlgorithmId.HEAP,
        "shell_sort": AlgorithmId.SHELL,
        "shell": AlgorithmId.SHELL,
        "shell sort": AlgorithmId.SHELL,
        "counting_sort": AlgorithmId.COUNTING,
        "counting": AlgorithmId.COUNTING,
        "counting sort": AlgorithmId.COUNTING,
        "radix_sort": AlgorithmId.RADIX,
        "radix": AlgorithmId.RADIX,
        "radix sort": AlgorithmId.RADIX,
        "radix sort (lsd)": AlgorithmId.RADIX,
    }

    @classmethod
    def get(cls, key: Union[str, AlgorithmId]) -> BaseSortAlgorithm:
        """Retrieves an algorithm instance by enum ID or string name."""
        if isinstance(key, AlgorithmId):
            algo_id = key
        else:
            normalized = key.strip().lower()
            if normalized in cls._STRING_LOOKUP:
                algo_id = cls._STRING_LOOKUP[normalized]
            else:
                raise KeyError(f"Unknown algorithm identifier: '{key}'. Supported: {list(cls._STRING_LOOKUP.keys())}")

        return cls._ALGORITHMS[algo_id]

    @classmethod
    def get_all(cls) -> List[BaseSortAlgorithm]:
        """Returns all registered algorithm instances in standard order."""
        return list(cls._ALGORITHMS.values())

    @classmethod
    def get_metadata(cls, key: Union[str, AlgorithmId]) -> AlgorithmMetadata:
        """Retrieves the metadata descriptor for an algorithm."""
        return cls.get(key).metadata

    @classmethod
    def get_comparison_algorithms(cls) -> List[BaseSortAlgorithm]:
        """Returns algorithms that sort by pairwise element comparison."""
        return [
            algo for algo in cls.get_all()
            if algo.id not in (AlgorithmId.COUNTING, AlgorithmId.RADIX)
        ]

    @classmethod
    def get_non_comparison_algorithms(cls) -> List[BaseSortAlgorithm]:
        """Returns linear/distribution non-comparison algorithms."""
        return [
            cls.get(AlgorithmId.COUNTING),
            cls.get(AlgorithmId.RADIX),
        ]

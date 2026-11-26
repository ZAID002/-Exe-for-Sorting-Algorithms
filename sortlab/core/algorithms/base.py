"""
Base interface and metadata structures for all SortLab sorting algorithms.
Provides dual-mode execution:
1. Fast benchmark execution with MetricsTracker.
2. Generator-based event emission for smooth, responsive UI visualization.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generator, List, Optional, Tuple

from sortlab.core.events import EventType, SortEvent
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.utils.constants import AlgorithmId, ComplexityClass, SortOrder


@dataclass(frozen=True)
class AlgorithmMetadata:
    """Theoretical, architectural, and educational metadata for a sorting algorithm."""
    id: AlgorithmId
    name: str
    category: str
    best_case: ComplexityClass
    avg_case: ComplexityClass
    worst_case: ComplexityClass
    space_complexity: ComplexityClass
    is_stable: bool
    is_in_place: bool
    is_comparison_based: bool
    is_adaptive: bool
    description: str
    complexity_explanation: str
    pseudocode: str
    advantages: Tuple[str, ...]
    disadvantages: Tuple[str, ...]


class BaseSortAlgorithm(ABC):
    """
    Abstract base class for all sorting algorithms in SortLab.
    Encapsulates theoretical complexity, direct benchmark execution,
    and event-driven animation generation.
    """

    @property
    @abstractmethod
    def metadata(self) -> AlgorithmMetadata:
        """Returns the theoretical and descriptive metadata of the algorithm."""
        pass

    @property
    def id(self) -> AlgorithmId:
        return self.metadata.id

    @property
    def name(self) -> str:
        return self.metadata.name

    @abstractmethod
    def sort(
        self,
        arr: List[int],
        order: SortOrder = SortOrder.ASCENDING,
        tracker: Optional[MetricsTracker] = None
    ) -> Tuple[List[int], SortMetrics]:
        """
        Executes a pure, high-speed sorting pass without generator overhead.
        Used for benchmarks, races, and automated correctness tests.
        Returns the sorted array copy and the final SortMetrics.
        """
        pass

    @abstractmethod
    def sort_generator(
        self,
        arr: List[int],
        order: SortOrder = SortOrder.ASCENDING
    ) -> Generator[SortEvent, None, None]:
        """
        Executes sorting as a Python generator, yielding a discrete SortEvent
        for each comparison, swap, write, index access, or state transition.
        Consumes a working copy of `arr`.
        """
        pass

    @staticmethod
    def is_out_of_order(val_a: int, val_b: int, order: SortOrder) -> bool:
        """
        Determines whether two elements are out of sorted order.
        In ASCENDING: a is out of order before b if a > b.
        In DESCENDING: a is out of order before b if a < b.
        """
        if order == SortOrder.ASCENDING:
            return val_a > val_b
        return val_a < val_b

    @staticmethod
    def should_precede(val_a: int, val_b: int, order: SortOrder) -> bool:
        """
        Determines whether val_a should come before val_b.
        In ASCENDING: a <= b.
        In DESCENDING: a >= b.
        """
        if order == SortOrder.ASCENDING:
            return val_a <= val_b
        return val_a >= val_b

"""
Quick Sort implementation for SortLab.
High-performance divide-and-conquer algorithm featuring Median-of-Three pivot selection
to avoid worst-case degeneration on already-sorted or reversed inputs.
"""
from typing import Generator, List, Optional, Tuple

from sortlab.core.algorithms.base import BaseSortAlgorithm, AlgorithmMetadata
from sortlab.core.events import EventType, SortEvent
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.utils.constants import AlgorithmId, ComplexityClass, SortOrder


class QuickSort(BaseSortAlgorithm):
    """
    Quick Sort partitions the array around a chosen pivot element,
    recursively sorting the subarrays before and after the pivot.
    """

    _METADATA = AlgorithmMetadata(
        id=AlgorithmId.QUICK,
        name="Quick Sort",
        category="Divide & Conquer / O(n log n)",
        best_case=ComplexityClass.O_N_LOG_N,
        avg_case=ComplexityClass.O_N_LOG_N,
        worst_case=ComplexityClass.O_N_SQUARED,
        space_complexity=ComplexityClass.O_LOG_N,
        is_stable=False,
        is_in_place=True,
        is_comparison_based=True,
        is_adaptive=False,
        description="Partitions array around a median-of-three pivot and recursively sorts subarrays in-place.",
        complexity_explanation=(
            "Best and Average Case O(n log n): When pivots divide partitions approximately evenly, recursion depth is log₂(n), "
            "with O(n) partitioning work per level.\n"
            "Worst Case O(n²): When partitions are extremely unbalanced (e.g. 1 and n-1), recursion depth becomes n. "
            "Median-of-three pivot selection strongly protects against this on sorted/reversed data."
        ),
        pseudocode=(
            "procedure quickSort(A, low, high)\n"
            "    if low < high then\n"
            "        pivotIdx := medianOfThree(A, low, high)\n"
            "        p := partition(A, low, high, pivotIdx)\n"
            "        quickSort(A, low, p - 1)\n"
            "        quickSort(A, p + 1, high)\n"
            "    end if\n"
            "end procedure"
        ),
        advantages=(
            "Typically the fastest comparison-based sorting algorithm in practice.",
            "In-place sorting requiring only O(log n) call stack space.",
            "Excellent CPU cache locality due to contiguous linear array partitioning.",
            "Median-of-three pivot prevents worst-case degeneration on pre-sorted arrays."
        ),
        disadvantages=(
            "Unstable sort.",
            "Worst case O(n²) if pivot choices repeatedly isolate extreme values.",
            "Recursive implementation introduces call stack overhead on deeply nested arrays."
        )
    )

    @property
    def metadata(self) -> AlgorithmMetadata:
        return self._METADATA

    def _median_of_three(self, data: List[int], low: int, high: int, order: SortOrder, tracker: MetricsTracker) -> int:
        """Finds median of data[low], data[mid], data[high] to minimize worst-case splits."""
        mid = (low + high) // 2
        a, b, c = data[low], data[mid], data[high]
        tracker.count_comparison(3)

        if (a <= b <= c) or (c <= b <= a):
            return mid
        elif (b <= a <= c) or (c <= a <= b):
            return low
        else:
            return high

    def sort(
        self,
        arr: List[int],
        order: SortOrder = SortOrder.ASCENDING,
        tracker: Optional[MetricsTracker] = None
    ) -> Tuple[List[int], SortMetrics]:
        if tracker is None:
            tracker = MetricsTracker()

        data = list(arr)
        n = len(data)
        tracker.start_timer()

        if n <= 1:
            tracker.stop_timer()
            return data, tracker.snapshot()

        def _partition(low: int, high: int) -> int:
            pivot_idx = self._median_of_three(data, low, high, order, tracker)
            data[pivot_idx], data[high] = data[high], data[pivot_idx]
            tracker.count_swap()
            tracker.count_write(2)

            pivot = data[high]
            i = low

            for j in range(low, high):
                tracker.count_comparison()
                tracker.count_access(2)
                if self.should_precede(data[j], pivot, order):
                    data[i], data[j] = data[j], data[i]
                    tracker.count_swap()
                    tracker.count_write(2)
                    i += 1

            data[i], data[high] = data[high], data[i]
            tracker.count_swap()
            tracker.count_write(2)
            return i

        def _quick_sort_recursive(low: int, high: int) -> None:
            tracker.enter_recursion()
            if low < high:
                p = _partition(low, high)
                _quick_sort_recursive(low, p - 1)
                _quick_sort_recursive(p + 1, high)
            tracker.exit_recursion()

        _quick_sort_recursive(0, n - 1)
        tracker.stop_timer()
        return data, tracker.snapshot()

    def sort_generator(
        self,
        arr: List[int],
        order: SortOrder = SortOrder.ASCENDING
    ) -> Generator[SortEvent, None, None]:
        data = list(arr)
        n = len(data)

        if n <= 1:
            if n == 1:
                yield SortEvent(EventType.MARK_SORTED, indices=(0,), values=(data[0],), description="Single element sorted.")
            yield SortEvent(EventType.COMPLETE, description="Sorting complete.")
            return

        yield SortEvent(EventType.STEP_INFO, description=f"Starting Quick Sort ({order.value}).")

        def _generator_quick_sort(low: int, high: int) -> Generator[SortEvent, None, None]:
            if low > high:
                return

            if low == high:
                yield SortEvent(
                    EventType.MARK_SORTED,
                    indices=(low,),
                    values=(data[low],),
                    description=f"Single-element partition at index {low} is sorted."
                )
                return

            yield SortEvent(
                EventType.SUBARRAY_BOUNDS,
                indices=(low, high),
                description=f"Partitioning active window [{low}..{high}]."
            )

            mid = (low + high) // 2
            a, b, c = data[low], data[mid], data[high]
            if (a <= b <= c) or (c <= b <= a):
                p_idx = mid
            elif (b <= a <= c) or (c <= a <= b):
                p_idx = low
            else:
                p_idx = high

            yield SortEvent(
                EventType.PIVOT_SELECT,
                indices=(p_idx,),
                values=(data[p_idx],),
                description=f"Selected pivot element {data[p_idx]} at index {p_idx}."
            )

            if p_idx != high:
                data[p_idx], data[high] = data[high], data[p_idx]
                yield SortEvent(
                    EventType.SWAP,
                    indices=(p_idx, high),
                    values=(data[p_idx], data[high]),
                    description=f"Moved pivot {data[high]} to partition boundary index {high}."
                )

            pivot = data[high]
            i = low

            for j in range(low, high):
                yield SortEvent(
                    EventType.COMPARE,
                    indices=(j, high),
                    values=(data[j], pivot),
                    description=f"Comparing element {data[j]} at {j} with pivot {pivot}."
                )

                if self.should_precede(data[j], pivot, order):
                    if i != j:
                        data[i], data[j] = data[j], data[i]
                        yield SortEvent(
                            EventType.SWAP,
                            indices=(i, j),
                            values=(data[i], data[j]),
                            description=f"Swapped {data[i]} and {data[j]} into left partition."
                        )
                    i += 1

            data[i], data[high] = data[high], data[i]
            yield SortEvent(
                EventType.SWAP,
                indices=(i, high),
                values=(data[i], data[high]),
                description=f"Placed pivot {data[i]} into final position {i}."
            )

            yield SortEvent(
                EventType.MARK_SORTED,
                indices=(i,),
                values=(data[i],),
                description=f"Pivot at index {i} finalized."
            )

            yield from _generator_quick_sort(low, i - 1)
            yield from _generator_quick_sort(i + 1, high)

        yield from _generator_quick_sort(0, n - 1)
        yield SortEvent(EventType.COMPLETE, description="Quick Sort completed.")

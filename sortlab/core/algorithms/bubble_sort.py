"""
Bubble Sort implementation for SortLab.
Features early-termination optimization for O(n) best-case performance on sorted inputs.
"""
from typing import Generator, List, Optional, Tuple

from sortlab.core.algorithms.base import BaseSortAlgorithm, AlgorithmMetadata
from sortlab.core.events import EventType, SortEvent
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.utils.constants import AlgorithmId, ComplexityClass, SortOrder


class BubbleSort(BaseSortAlgorithm):
    """
    Bubble Sort repeatedly steps through the list, compares adjacent elements,
    and swaps them if they are in the wrong order.
    """

    _METADATA = AlgorithmMetadata(
        id=AlgorithmId.BUBBLE,
        name="Bubble Sort",
        category="Comparison / Quadratic",
        best_case=ComplexityClass.O_N,
        avg_case=ComplexityClass.O_N_SQUARED,
        worst_case=ComplexityClass.O_N_SQUARED,
        space_complexity=ComplexityClass.O_1,
        is_stable=True,
        is_in_place=True,
        is_comparison_based=True,
        is_adaptive=True,
        description="Repeatedly swaps adjacent elements if they are in the wrong order until no swaps occur.",
        complexity_explanation=(
            "Best Case O(n): When the array is already sorted, only one pass of (n-1) comparisons is needed "
            "with zero swaps, triggering early termination.\n"
            "Worst Case O(n²): When the array is completely reversed, every pass performs swaps, totaling n(n-1)/2 operations.\n"
            "Average Case O(n²): Random permutations require on average n(n-1)/4 swaps and comparisons."
        ),
        pseudocode=(
            "procedure bubbleSort(A : list of sortable items)\n"
            "    n := length(A)\n"
            "    repeat\n"
            "        swapped := false\n"
            "        for i := 1 to n - 1 inclusive do\n"
            "            if A[i-1] > A[i] then\n"
            "                swap(A[i-1], A[i])\n"
            "                swapped := true\n"
            "            end if\n"
            "        end for\n"
            "        n := n - 1\n"
            "    until not swapped\n"
            "end procedure"
        ),
        advantages=(
            "Very simple to understand and implement.",
            "Detects sorted arrays in O(n) linear time with early exit flag.",
            "In-place sorting requiring only O(1) auxiliary memory.",
            "Stable sorting algorithm (maintains relative order of equal keys)."
        ),
        disadvantages=(
            "O(n²) average and worst-case time complexity makes it impractical for large datasets.",
            "High number of swap operations compared to Insertion Sort.",
            "Substantially outperformed by O(n log n) divide-and-conquer algorithms."
        )
    )

    @property
    def metadata(self) -> AlgorithmMetadata:
        return self._METADATA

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

        for i in range(n):
            swapped = False
            for j in range(0, n - 1 - i):
                tracker.count_comparison()
                tracker.count_access(2)
                if self.is_out_of_order(data[j], data[j + 1], order):
                    data[j], data[j + 1] = data[j + 1], data[j]
                    tracker.count_swap()
                    tracker.count_write(2)
                    swapped = True
            if not swapped:
                break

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

        yield SortEvent(EventType.STEP_INFO, description=f"Starting Bubble Sort ({order.value}).")

        for i in range(n):
            swapped = False
            for j in range(0, n - 1 - i):
                yield SortEvent(
                    EventType.COMPARE,
                    indices=(j, j + 1),
                    values=(data[j], data[j + 1]),
                    description=f"Comparing indices {j} ({data[j]}) and {j + 1} ({data[j + 1]})."
                )

                if self.is_out_of_order(data[j], data[j + 1], order):
                    data[j], data[j + 1] = data[j + 1], data[j]
                    swapped = True
                    yield SortEvent(
                        EventType.SWAP,
                        indices=(j, j + 1),
                        values=(data[j], data[j + 1]),
                        description=f"Swapped indices {j} and {j + 1}."
                    )

            yield SortEvent(
                EventType.MARK_SORTED,
                indices=(n - 1 - i,),
                values=(data[n - 1 - i],),
                description=f"Element at index {n - 1 - i} placed in sorted position."
            )

            if not swapped:
                remaining = tuple(range(n - 1 - i))
                if remaining:
                    yield SortEvent(
                        EventType.MARK_SORTED,
                        indices=remaining,
                        values=tuple(data[k] for k in remaining),
                        description="No swaps detected in pass; remaining elements already sorted."
                    )
                break

        yield SortEvent(EventType.COMPLETE, description="Bubble Sort completed.")

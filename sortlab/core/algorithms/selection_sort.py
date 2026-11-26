"""
Selection Sort implementation for SortLab.
Finds the minimum (or maximum) element from the unsorted subarray and moves it to the beginning.
"""
from typing import Generator, List, Optional, Tuple

from sortlab.core.algorithms.base import BaseSortAlgorithm, AlgorithmMetadata
from sortlab.core.events import EventType, SortEvent
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.utils.constants import AlgorithmId, ComplexityClass, SortOrder


class SelectionSort(BaseSortAlgorithm):
    """
    Selection Sort divides the array into a sorted and unsorted region,
    repeatedly picking the smallest (or largest) remaining element.
    """

    _METADATA = AlgorithmMetadata(
        id=AlgorithmId.SELECTION,
        name="Selection Sort",
        category="Comparison / Quadratic",
        best_case=ComplexityClass.O_N_SQUARED,
        avg_case=ComplexityClass.O_N_SQUARED,
        worst_case=ComplexityClass.O_N_SQUARED,
        space_complexity=ComplexityClass.O_1,
        is_stable=False,
        is_in_place=True,
        is_comparison_based=True,
        is_adaptive=False,
        description="Repeatedly selects the minimum element from the unsorted subarray and swaps it with the leftmost unsorted element.",
        complexity_explanation=(
            "Best, Average, and Worst Case O(n²): Selection sort always scans the entire remaining unsorted prefix, "
            "making exactly (n - 1) + (n - 2) + ... + 1 = n(n - 1)/2 comparisons regardless of whether the array is sorted, reversed, or random."
        ),
        pseudocode=(
            "procedure selectionSort(A : list of sortable items)\n"
            "    n := length(A)\n"
            "    for i := 0 to n - 2 do\n"
            "        minIdx := i\n"
            "        for j := i + 1 to n - 1 do\n"
            "            if A[j] < A[minIdx] then\n"
            "                minIdx := j\n"
            "            end if\n"
            "        end for\n"
            "        if minIdx != i then\n"
            "            swap(A[i], A[minIdx])\n"
            "        end if\n"
            "    end for\n"
            "end procedure"
        ),
        advantages=(
            "Minimal memory write operations (at most n - 1 swaps total).",
            "In-place sorting requiring only O(1) auxiliary memory.",
            "Simple implementation with predictable comparison counts.",
            "Performs well on small arrays where memory write operations are expensive (e.g. Flash/EEPROM)."
        ),
        disadvantages=(
            "O(n²) time complexity in all cases; does not adapt to already-sorted data.",
            "Unstable sort (may change relative order of identical elements).",
            "Slow compared to O(n log n) algorithms."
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

        for i in range(n - 1):
            target_idx = i
            for j in range(i + 1, n):
                tracker.count_comparison()
                tracker.count_access(2)
                if self.is_out_of_order(data[target_idx], data[j], order):
                    target_idx = j

            if target_idx != i:
                data[i], data[target_idx] = data[target_idx], data[i]
                tracker.count_swap()
                tracker.count_write(2)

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

        yield SortEvent(EventType.STEP_INFO, description=f"Starting Selection Sort ({order.value}).")

        for i in range(n - 1):
            target_idx = i
            yield SortEvent(
                EventType.PIVOT_SELECT,
                indices=(target_idx,),
                values=(data[target_idx],),
                description=f"Current target set at index {target_idx} (val: {data[target_idx]})."
            )

            for j in range(i + 1, n):
                yield SortEvent(
                    EventType.COMPARE,
                    indices=(target_idx, j),
                    values=(data[target_idx], data[j]),
                    description=f"Comparing candidate {data[j]} at {j} with target {data[target_idx]} at {target_idx}."
                )

                if self.is_out_of_order(data[target_idx], data[j], order):
                    target_idx = j
                    yield SortEvent(
                        EventType.PIVOT_SELECT,
                        indices=(target_idx,),
                        values=(data[target_idx],),
                        description=f"New extreme found: {data[target_idx]} at index {target_idx}."
                    )

            if target_idx != i:
                data[i], data[target_idx] = data[target_idx], data[i]
                yield SortEvent(
                    EventType.SWAP,
                    indices=(i, target_idx),
                    values=(data[i], data[target_idx]),
                    description=f"Swapped index {i} with extreme index {target_idx}."
                )

            yield SortEvent(
                EventType.MARK_SORTED,
                indices=(i,),
                values=(data[i],),
                description=f"Index {i} placed in final sorted position."
            )

        yield SortEvent(
            EventType.MARK_SORTED,
            indices=(n - 1,),
            values=(data[n - 1],),
            description="Final element in sorted position."
        )
        yield SortEvent(EventType.COMPLETE, description="Selection Sort completed.")

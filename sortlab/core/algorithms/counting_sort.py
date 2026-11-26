"""
Counting Sort implementation for SortLab.
Non-comparison linear integer sort supporting negative numbers, duplicates, and stable ordering.
"""
from typing import Generator, List, Optional, Tuple

from sortlab.core.algorithms.base import BaseSortAlgorithm, AlgorithmMetadata
from sortlab.core.events import EventType, SortEvent
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.utils.constants import AlgorithmId, ComplexityClass, SortOrder


class CountingSort(BaseSortAlgorithm):
    """
    Counting Sort tallies the frequencies of each unique element within [min, max],
    computes cumulative positions, and reconstructs the sorted output stably.
    """

    _METADATA = AlgorithmMetadata(
        id=AlgorithmId.COUNTING,
        name="Counting Sort",
        category="Non-Comparison / Linear Integer",
        best_case=ComplexityClass.O_N_PLUS_K,
        avg_case=ComplexityClass.O_N_PLUS_K,
        worst_case=ComplexityClass.O_N_PLUS_K,
        space_complexity=ComplexityClass.O_N_PLUS_K,
        is_stable=True,
        is_in_place=False,
        is_comparison_based=False,
        is_adaptive=False,
        description="Linear time algorithm that counts occurrences of each distinct integer key and places elements using cumulative frequencies.",
        complexity_explanation=(
            "Linear Time O(n + k) in all cases: Where n is the array length and k = max - min + 1 is the integer range span. "
            "Because elements are placed directly via array indexing rather than pairwise comparisons, it bypasses the Ω(n log n) comparison sort lower bound."
        ),
        pseudocode=(
            "procedure countingSort(A, minVal, maxVal)\n"
            "    k := maxVal - minVal + 1\n"
            "    count := array of k zeros\n"
            "    output := array of length(A) zeros\n"
            "    for each x in A do count[x - minVal]++\n"
            "    accumulate cumulative frequencies in count\n"
            "    for i := length(A) - 1 downto 0 do\n"
            "        output[count[A[i] - minVal] - 1] := A[i]\n"
            "        count[A[i] - minVal]--\n"
            "    end for\n"
            "    copy output into A\n"
            "end procedure"
        ),
        advantages=(
            "Linear time complexity O(n + k); dramatically faster than comparison sorts when k = O(n).",
            "Stable sorting algorithm.",
            "Operates without pairwise comparisons (0 element comparisons).",
            "Optimal choice for sorting integers with known, narrow value spans."
        ),
        disadvantages=(
            "Only works with discrete integer keys (or objects convertible to integers).",
            "Auxiliary space requirement O(n + k) is prohibitive if the range span k is huge (e.g. 1 to 10^9).",
            "Not an in-place sort."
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

        min_val = min(data)
        max_val = max(data)
        k = max_val - min_val + 1

        tracker.track_aux_memory(k + n)

        count = [0] * k
        for val in data:
            tracker.count_access()
            count[val - min_val] += 1
            tracker.count_write()

        if order == SortOrder.ASCENDING:
            for i in range(1, k):
                count[i] += count[i - 1]
                tracker.count_write()
        else:
            for i in range(k - 2, -1, -1):
                count[i] += count[i + 1]
                tracker.count_write()

        output = [0] * n
        for i in range(n - 1, -1, -1):
            val = data[i]
            tracker.count_access()
            offset = val - min_val
            pos = count[offset] - 1
            output[pos] = val
            tracker.count_write()
            count[offset] -= 1

        for i in range(n):
            data[i] = output[i]
            tracker.count_write()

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

        yield SortEvent(EventType.STEP_INFO, description=f"Starting Counting Sort ({order.value}).")

        min_val = min(data)
        max_val = max(data)
        k = max_val - min_val + 1

        yield SortEvent(
            EventType.STEP_INFO,
            description=f"Identified integer range: [{min_val}..{max_val}] (span: {k})."
        )

        count = [0] * k
        for idx, val in enumerate(data):
            offset = val - min_val
            count[offset] += 1
            yield SortEvent(
                EventType.AUX_WRITE,
                indices=(idx,),
                values=(val,),
                aux_data={"bucket": offset, "count": count[offset]},
                description=f"Counted occurrence of value {val} into bucket {offset}."
            )

        if order == SortOrder.ASCENDING:
            for i in range(1, k):
                count[i] += count[i - 1]
        else:
            for i in range(k - 2, -1, -1):
                count[i] += count[i + 1]

        yield SortEvent(
            EventType.STEP_INFO,
            description=f"Accumulated cumulative frequency prefixes ({order.value})."
        )

        output = [0] * n
        for i in range(n - 1, -1, -1):
            val = data[i]
            offset = val - min_val
            pos = count[offset] - 1
            output[pos] = val
            count[offset] -= 1

        for i in range(n):
            data[i] = output[i]
            yield SortEvent(
                EventType.OVERWRITE,
                indices=(i,),
                values=(data[i],),
                description=f"Placed element {data[i]} in position {i}."
            )

        yield SortEvent(
            EventType.MARK_SORTED,
            indices=tuple(range(n)),
            values=tuple(data),
            description="All elements placed in final sorted position."
        )
        yield SortEvent(EventType.COMPLETE, description="Counting Sort completed.")

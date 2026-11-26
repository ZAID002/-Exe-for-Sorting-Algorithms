"""
Radix Sort (LSD) implementation for SortLab.
Non-comparison integer sorting algorithm with base-10 digit extraction,
supporting negative numbers, duplicates, and stable ascending/descending ordering.
"""
from typing import Generator, List, Optional, Tuple

from sortlab.core.algorithms.base import BaseSortAlgorithm, AlgorithmMetadata
from sortlab.core.events import EventType, SortEvent
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.utils.constants import AlgorithmId, ComplexityClass, SortOrder


class RadixSort(BaseSortAlgorithm):
    """
    Least Significant Digit (LSD) Radix Sort processes integer keys digit by digit,
    starting from the units place up to the most significant digit using stable sub-passes.
    """

    _METADATA = AlgorithmMetadata(
        id=AlgorithmId.RADIX,
        name="Radix Sort (LSD)",
        category="Non-Comparison / Multi-Pass Integer",
        best_case=ComplexityClass.O_N_K,
        avg_case=ComplexityClass.O_N_K,
        worst_case=ComplexityClass.O_N_K,
        space_complexity=ComplexityClass.O_N_PLUS_K,
        is_stable=True,
        is_in_place=False,
        is_comparison_based=False,
        is_adaptive=False,
        description="Processes integers digit-by-digit from least to most significant using stable bucket passes.",
        complexity_explanation=(
            "Linear Time O(d · (n + k)): Where d is the number of digits in the maximum number, and k is the radix base (base 10). "
            "For fixed key lengths, d is constant, yielding linear O(n) performance without pairwise comparisons."
        ),
        pseudocode=(
            "procedure radixSortLSD(A)\n"
            "    shift negative values to non-negative domain\n"
            "    maxVal := max(A)\n"
            "    exp := 1\n"
            "    while maxVal / exp > 0 do\n"
            "        countingSortByDigit(A, exp)\n"
            "        exp := exp * 10\n"
            "    end while\n"
            "    shift values back to original domain\n"
            "end procedure"
        ),
        advantages=(
            "Linear asymptotic complexity O(d · (n + k)) when key lengths d are bounded.",
            "Stable sorting algorithm.",
            "Avoids comparison bounds Ω(n log n) by exploiting positional number systems.",
            "Independent of initial sortedness."
        ),
        disadvantages=(
            "Requires auxiliary memory O(n + k) for digit count buffers.",
            "Not in-place.",
            "Constant factors can be higher than QuickSort unless keys are short integers."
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
        offset = -min_val if min_val < 0 else 0

        if offset > 0:
            for i in range(n):
                data[i] += offset
                tracker.count_write()

        max_val = max(data)
        tracker.track_aux_memory(n + 10)

        def _counting_sort_digit(exp: int) -> None:
            output = [0] * n
            count = [0] * 10

            for i in range(n):
                tracker.count_access()
                digit = (data[i] // exp) % 10
                count[digit] += 1
                tracker.count_write()

            if order == SortOrder.ASCENDING:
                for i in range(1, 10):
                    count[i] += count[i - 1]
                    tracker.count_write()
            else:
                for i in range(8, -1, -1):
                    count[i] += count[i + 1]
                    tracker.count_write()

            for i in range(n - 1, -1, -1):
                tracker.count_access()
                digit = (data[i] // exp) % 10
                pos = count[digit] - 1
                output[pos] = data[i]
                tracker.count_write()
                count[digit] -= 1

            for i in range(n):
                data[i] = output[i]
                tracker.count_write()

        exp = 1
        while max_val // exp > 0:
            _counting_sort_digit(exp)
            exp *= 10

        if offset > 0:
            for i in range(n):
                data[i] -= offset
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

        yield SortEvent(EventType.STEP_INFO, description=f"Starting Radix Sort LSD ({order.value}).")

        min_val = min(data)
        offset = -min_val if min_val < 0 else 0

        if offset > 0:
            yield SortEvent(
                EventType.STEP_INFO,
                description=f"Offsetting negative numbers by +{offset} to non-negative domain."
            )
            for i in range(n):
                data[i] += offset

        max_val = max(data)
        exp = 1
        pass_num = 1

        while max_val // exp > 0:
            yield SortEvent(
                EventType.STEP_INFO,
                description=f"Pass {pass_num}: Sorting by digit place {exp}."
            )

            output = [0] * n
            count = [0] * 10

            for i in range(n):
                digit = (data[i] // exp) % 10
                count[digit] += 1
                yield SortEvent(
                    EventType.AUX_WRITE,
                    indices=(i,),
                    values=(data[i],),
                    aux_data={"digit": digit, "bucket": digit, "exp": exp},
                    description=f"Digit {digit} extracted from element {data[i]}."
                )

            if order == SortOrder.ASCENDING:
                for i in range(1, 10):
                    count[i] += count[i - 1]
            else:
                for i in range(8, -1, -1):
                    count[i] += count[i + 1]

            for i in range(n - 1, -1, -1):
                digit = (data[i] // exp) % 10
                pos = count[digit] - 1
                output[pos] = data[i]
                count[digit] -= 1

            for i in range(n):
                data[i] = output[i]
                yield SortEvent(
                    EventType.OVERWRITE,
                    indices=(i,),
                    values=(data[i],),
                    description=f"Replaced index {i} with bucket element {data[i]}."
                )

            exp *= 10
            pass_num += 1

        if offset > 0:
            yield SortEvent(
                EventType.STEP_INFO,
                description=f"Restoring original numbers by subtracting offset -{offset}."
            )
            for i in range(n):
                data[i] -= offset
                yield SortEvent(
                    EventType.OVERWRITE,
                    indices=(i,),
                    values=(data[i],),
                    description=f"Restored index {i} to {data[i]}."
                )

        yield SortEvent(
            EventType.MARK_SORTED,
            indices=tuple(range(n)),
            values=tuple(data),
            description="Radix Sort completed."
        )
        yield SortEvent(EventType.COMPLETE, description="Radix Sort completed.")

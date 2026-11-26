"""
Shell Sort implementation for SortLab.
Sub-quadratic comparison sort utilizing Knuth's diminishing increment sequence (h = 3h + 1).
"""
from typing import Generator, List, Optional, Tuple

from sortlab.core.algorithms.base import BaseSortAlgorithm, AlgorithmMetadata
from sortlab.core.events import EventType, SortEvent
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.utils.constants import AlgorithmId, ComplexityClass, SortOrder


class ShellSort(BaseSortAlgorithm):
    """
    Shell Sort improves upon insertion sort by comparing elements separated
    by a diminishing gap sequence, moving out-of-place items across large strides.
    """

    _METADATA = AlgorithmMetadata(
        id=AlgorithmId.SHELL,
        name="Shell Sort",
        category="Sub-quadratic / Diminishing Increment",
        best_case=ComplexityClass.O_N_LOG_N,
        avg_case=ComplexityClass.O_N_LOG_N,
        worst_case=ComplexityClass.O_N_SQUARED,
        space_complexity=ComplexityClass.O_1,
        is_stable=False,
        is_in_place=True,
        is_comparison_based=True,
        is_adaptive=True,
        description="Generalization of insertion sort allowing exchange of distant items via Knuth's diminishing gap sequence.",
        complexity_explanation=(
            "Complexity depends on gap sequence: With Knuth's sequence h = 3h + 1, average runtime is approximately O(n^1.3) to O(n^1.5).\n"
            "Best Case O(n log n): When the array is already sorted, each gap pass runs in linear time.\n"
            "Worst Case O(n²): Certain pathological permutations with poor gap alignment can degrade to O(n²)."
        ),
        pseudocode=(
            "procedure shellSort(A)\n"
            "    gap := 1\n"
            "    while gap < length(A) / 3 do\n"
            "        gap := 3 * gap + 1\n"
            "    end while\n"
            "    while gap >= 1 do\n"
            "        for i := gap to length(A) - 1 do\n"
            "            temp := A[i]\n"
            "            j := i\n"
            "            while j >= gap and A[j - gap] > temp do\n"
            "                A[j] := A[j - gap]\n"
            "                j := j - gap\n"
            "            end while\n"
            "            A[j] := temp\n"
            "        end for\n"
            "        gap := gap / 3\n"
            "    end while\n"
            "end procedure"
        ),
        advantages=(
            "In-place algorithm requiring only O(1) auxiliary space.",
            "Substantially faster than simple O(n²) sorts without recursion overhead.",
            "Simple implementation with no memory allocations.",
            "Performs well on medium-sized arrays (N <= a few thousands)."
        ),
        disadvantages=(
            "Unstable sort.",
            "Slower than modern O(n log n) algorithms (QuickSort, MergeSort) on large arrays.",
            "Performance is tightly coupled to the chosen gap sequence."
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

        gap = 1
        while gap < n // 3:
            gap = 3 * gap + 1

        while gap >= 1:
            for i in range(gap, n):
                temp = data[i]
                tracker.count_access()
                j = i

                while j >= gap:
                    tracker.count_comparison()
                    tracker.count_access()
                    if self.is_out_of_order(data[j - gap], temp, order):
                        data[j] = data[j - gap]
                        tracker.count_write()
                        j -= gap
                    else:
                        break

                data[j] = temp
                tracker.count_write()

            gap //= 3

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

        yield SortEvent(EventType.STEP_INFO, description=f"Starting Shell Sort ({order.value}).")

        gap = 1
        while gap < n // 3:
            gap = 3 * gap + 1

        while gap >= 1:
            yield SortEvent(
                EventType.STEP_INFO,
                description=f"Active stride gap: h = {gap}."
            )

            for i in range(gap, n):
                temp = data[i]
                yield SortEvent(
                    EventType.PIVOT_SELECT,
                    indices=(i,),
                    values=(temp,),
                    description=f"Inspecting element {temp} at index {i} with gap {gap}."
                )

                j = i
                while j >= gap:
                    yield SortEvent(
                        EventType.COMPARE,
                        indices=(j - gap, j),
                        values=(data[j - gap], temp),
                        description=f"Comparing distant items: data[{j - gap}] ({data[j - gap]}) with temp ({temp})."
                    )

                    if self.is_out_of_order(data[j - gap], temp, order):
                        data[j] = data[j - gap]
                        yield SortEvent(
                            EventType.OVERWRITE,
                            indices=(j,),
                            values=(data[j],),
                            description=f"Shifted element at {j - gap} forward to index {j}."
                        )
                        j -= gap
                    else:
                        break

                data[j] = temp
                yield SortEvent(
                    EventType.OVERWRITE,
                    indices=(j,),
                    values=(temp,),
                    description=f"Placed temp {temp} at position {j}."
                )

            gap //= 3

        yield SortEvent(
            EventType.MARK_SORTED,
            indices=tuple(range(n)),
            values=tuple(data),
            description="Array fully sorted."
        )
        yield SortEvent(EventType.COMPLETE, description="Shell Sort completed.")

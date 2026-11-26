"""
Insertion Sort implementation for SortLab.
Adaptive sorting algorithm with optimal O(n) runtime on already-sorted or nearly-sorted data.
"""
from typing import Generator, List, Optional, Tuple

from sortlab.core.algorithms.base import BaseSortAlgorithm, AlgorithmMetadata
from sortlab.core.events import EventType, SortEvent
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.utils.constants import AlgorithmId, ComplexityClass, SortOrder


class InsertionSort(BaseSortAlgorithm):
    """
    Insertion Sort builds the final sorted array one item at a time,
    shifting larger elements rightward to make space for the key.
    """

    _METADATA = AlgorithmMetadata(
        id=AlgorithmId.INSERTION,
        name="Insertion Sort",
        category="Comparison / Quadratic",
        best_case=ComplexityClass.O_N,
        avg_case=ComplexityClass.O_N_SQUARED,
        worst_case=ComplexityClass.O_N_SQUARED,
        space_complexity=ComplexityClass.O_1,
        is_stable=True,
        is_in_place=True,
        is_comparison_based=True,
        is_adaptive=True,
        description="Builds sorted array one element at a time by repeatedly picking the next item and inserting it into its proper place.",
        complexity_explanation=(
            "Best Case O(n): When input is already sorted, each key is compared exactly once with its immediate left neighbor, doing n-1 comparisons and 0 shifts.\n"
            "Worst Case O(n²): When array is in reverse order, each element i must be compared and shifted across all i preceding items, taking n(n-1)/2 operations.\n"
            "Average Case O(n²): Random arrays require shifting on average i/2 elements per insertion."
        ),
        pseudocode=(
            "procedure insertionSort(A : list of sortable items)\n"
            "    for i := 1 to length(A) - 1 do\n"
            "        key := A[i]\n"
            "        j := i - 1\n"
            "        while j >= 0 and A[j] > key do\n"
            "            A[j + 1] := A[j]\n"
            "            j := j - 1\n"
            "        end while\n"
            "        A[j + 1] := key\n"
            "    end for\n"
            "end procedure"
        ),
        advantages=(
            "Adaptive: Runs in O(n) linear time on already-sorted or nearly-sorted data.",
            "Online: Can sort a list as it receives data dynamically.",
            "Stable and in-place with O(1) auxiliary space.",
            "Very low overhead; often faster than QuickSort on small arrays (N <= 16-32)."
        ),
        disadvantages=(
            "O(n²) average and worst-case performance makes it unsuitable for large unsorted lists.",
            "Requires many shift operations when smaller elements appear near the end."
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

        for i in range(1, n):
            key = data[i]
            tracker.count_access()
            j = i - 1

            while j >= 0:
                tracker.count_comparison()
                tracker.count_access()
                if self.is_out_of_order(data[j], key, order):
                    data[j + 1] = data[j]
                    tracker.count_write()
                    j -= 1
                else:
                    break

            data[j + 1] = key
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

        yield SortEvent(EventType.STEP_INFO, description=f"Starting Insertion Sort ({order.value}).")
        yield SortEvent(EventType.MARK_SORTED, indices=(0,), values=(data[0],), description="Initial element sorted trivially.")

        for i in range(1, n):
            key = data[i]
            yield SortEvent(
                EventType.PIVOT_SELECT,
                indices=(i,),
                values=(key,),
                description=f"Selected key {key} at index {i}."
            )

            j = i - 1
            while j >= 0:
                yield SortEvent(
                    EventType.COMPARE,
                    indices=(j, j + 1),
                    values=(data[j], key),
                    description=f"Comparing element {data[j]} at {j} with key {key}."
                )

                if self.is_out_of_order(data[j], key, order):
                    data[j + 1] = data[j]
                    yield SortEvent(
                        EventType.OVERWRITE,
                        indices=(j + 1,),
                        values=(data[j + 1],),
                        description=f"Shifted {data[j]} right to index {j + 1}."
                    )
                    j -= 1
                else:
                    break

            data[j + 1] = key
            yield SortEvent(
                EventType.OVERWRITE,
                indices=(j + 1,),
                values=(key,),
                description=f"Inserted key {key} into position {j + 1}."
            )

            yield SortEvent(
                EventType.MARK_SORTED,
                indices=tuple(range(i + 1)),
                values=tuple(data[k] for k in range(i + 1)),
                description=f"Subarray [0..{i}] is now sorted."
            )

        yield SortEvent(EventType.COMPLETE, description="Insertion Sort completed.")

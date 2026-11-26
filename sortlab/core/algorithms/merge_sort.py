"""
Merge Sort implementation for SortLab.
Divide-and-conquer algorithm with guaranteed O(n log n) time complexity and stable element ordering.
"""
from typing import Generator, List, Optional, Tuple

from sortlab.core.algorithms.base import BaseSortAlgorithm, AlgorithmMetadata
from sortlab.core.events import EventType, SortEvent
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.utils.constants import AlgorithmId, ComplexityClass, SortOrder


class MergeSort(BaseSortAlgorithm):
    """
    Merge Sort divides the array into halves, recursively sorts them,
    and merges the two sorted halves back into a combined sorted sequence.
    """

    _METADATA = AlgorithmMetadata(
        id=AlgorithmId.MERGE,
        name="Merge Sort",
        category="Divide & Conquer / O(n log n)",
        best_case=ComplexityClass.O_N_LOG_N,
        avg_case=ComplexityClass.O_N_LOG_N,
        worst_case=ComplexityClass.O_N_LOG_N,
        space_complexity=ComplexityClass.O_N,
        is_stable=True,
        is_in_place=False,
        is_comparison_based=True,
        is_adaptive=False,
        description="Recursively divides input array into equal halves, sorts each half, and merges them using auxiliary memory.",
        complexity_explanation=(
            "Guaranteed O(n log n) in all cases: Recurrence relation T(n) = 2T(n/2) + O(n). "
            "The recursion tree has depth log₂(n), and merging n elements at each level takes O(n) work, "
            "independent of initial input permutations."
        ),
        pseudocode=(
            "procedure mergeSort(A, left, right)\n"
            "    if left < right then\n"
            "        mid := (left + right) / 2\n"
            "        mergeSort(A, left, mid)\n"
            "        mergeSort(A, mid + 1, right)\n"
            "        merge(A, left, mid, right)\n"
            "    end if\n"
            "end procedure"
        ),
        advantages=(
            "Predictable, guaranteed O(n log n) performance even in worst-case scenarios.",
            "Stable sorting algorithm.",
            "Ideal for sorting linked lists (no random access required) and external sorting (huge disk datasets).",
            "Naturally parallelizable across divide-and-conquer branches."
        ),
        disadvantages=(
            "Requires O(n) auxiliary memory for buffer merging.",
            "Higher memory footprint and copying overhead than in-place algorithms like QuickSort or HeapSort.",
            "Not adaptive to pre-sorted inputs in standard implementation."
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

        def _merge(left: int, mid: int, right: int) -> None:
            temp: List[int] = []
            i, j = left, mid + 1

            while i <= mid and j <= right:
                tracker.count_comparison()
                tracker.count_access(2)
                if self.should_precede(data[i], data[j], order):
                    temp.append(data[i])
                    i += 1
                else:
                    temp.append(data[j])
                    j += 1

            while i <= mid:
                tracker.count_access()
                temp.append(data[i])
                i += 1

            while j <= right:
                tracker.count_access()
                temp.append(data[j])
                j += 1

            tracker.track_aux_memory(len(temp))
            for idx, val in enumerate(temp):
                data[left + idx] = val
                tracker.count_write()

        def _merge_sort_recursive(left: int, right: int) -> None:
            tracker.enter_recursion()
            if left < right:
                mid = (left + right) // 2
                _merge_sort_recursive(left, mid)
                _merge_sort_recursive(mid + 1, right)
                _merge(left, mid, right)
            tracker.exit_recursion()

        _merge_sort_recursive(0, n - 1)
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

        yield SortEvent(EventType.STEP_INFO, description=f"Starting Merge Sort ({order.value}).")

        def _generator_merge_sort(left: int, right: int) -> Generator[SortEvent, None, None]:
            if left >= right:
                return

            mid = (left + right) // 2
            yield SortEvent(
                EventType.SUBARRAY_BOUNDS,
                indices=(left, right),
                description=f"Dividing subarray [{left}..{right}] at mid={mid}."
            )

            yield from _generator_merge_sort(left, mid)
            yield from _generator_merge_sort(mid + 1, right)

            yield SortEvent(
                EventType.SUBARRAY_BOUNDS,
                indices=(left, right),
                description=f"Merging sorted subarrays [{left}..{mid}] and [{mid+1}..{right}]."
            )

            temp: List[int] = []
            i, j = left, mid + 1

            while i <= mid and j <= right:
                yield SortEvent(
                    EventType.COMPARE,
                    indices=(i, j),
                    values=(data[i], data[j]),
                    description=f"Comparing left element {data[i]} at {i} with right {data[j]} at {j}."
                )

                if self.should_precede(data[i], data[j], order):
                    temp.append(data[i])
                    yield SortEvent(
                        EventType.AUX_WRITE,
                        indices=(i,),
                        values=(data[i],),
                        description=f"Selected left element {data[i]} into merge buffer."
                    )
                    i += 1
                else:
                    temp.append(data[j])
                    yield SortEvent(
                        EventType.AUX_WRITE,
                        indices=(j,),
                        values=(data[j],),
                        description=f"Selected right element {data[j]} into merge buffer."
                    )
                    j += 1

            while i <= mid:
                temp.append(data[i])
                yield SortEvent(
                    EventType.AUX_WRITE,
                    indices=(i,),
                    values=(data[i],),
                    description=f"Appended remaining left element {data[i]}."
                )
                i += 1

            while j <= right:
                temp.append(data[j])
                yield SortEvent(
                    EventType.AUX_WRITE,
                    indices=(j,),
                    values=(data[j],),
                    description=f"Appended remaining right element {data[j]}."
                )
                j += 1

            for idx, val in enumerate(temp):
                dest = left + idx
                data[dest] = val
                yield SortEvent(
                    EventType.OVERWRITE,
                    indices=(dest,),
                    values=(val,),
                    description=f"Overwrote index {dest} with merged value {val}."
                )

            if left == 0 and right == n - 1:
                yield SortEvent(
                    EventType.MARK_SORTED,
                    indices=tuple(range(n)),
                    values=tuple(data),
                    description="All elements merged and sorted."
                )

        yield from _generator_merge_sort(0, n - 1)
        yield SortEvent(EventType.COMPLETE, description="Merge Sort completed.")

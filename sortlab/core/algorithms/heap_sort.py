"""
Heap Sort implementation for SortLab.
In-place comparison-based sorting utilizing a binary heap data structure with guaranteed O(n log n) runtime.
"""
from typing import Generator, List, Optional, Tuple

from sortlab.core.algorithms.base import BaseSortAlgorithm, AlgorithmMetadata
from sortlab.core.events import EventType, SortEvent
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.utils.constants import AlgorithmId, ComplexityClass, SortOrder


class HeapSort(BaseSortAlgorithm):
    """
    Heap Sort transforms the array into a binary max-heap (for ascending)
    or min-heap (for descending), repeatedly moving the root to the end.
    """

    _METADATA = AlgorithmMetadata(
        id=AlgorithmId.HEAP,
        name="Heap Sort",
        category="Tree-based Selection / O(n log n)",
        best_case=ComplexityClass.O_N_LOG_N,
        avg_case=ComplexityClass.O_N_LOG_N,
        worst_case=ComplexityClass.O_N_LOG_N,
        space_complexity=ComplexityClass.O_1,
        is_stable=False,
        is_in_place=True,
        is_comparison_based=True,
        is_adaptive=False,
        description="Builds an in-place binary heap and repeatedly extracts the root extreme element to the sorted partition.",
        complexity_explanation=(
            "Guaranteed O(n log n) in all cases: Building the initial heap takes O(n) time using Floyd's algorithm. "
            "Then, n - 1 successive deletions of the root element each take O(log n) sift-down steps, yielding O(n log n) total time."
        ),
        pseudocode=(
            "procedure heapSort(A)\n"
            "    buildHeap(A)\n"
            "    for i := length(A) - 1 downto 1 do\n"
            "        swap(A[0], A[i])\n"
            "        siftDown(A, 0, i)\n"
            "    end for\n"
            "end procedure"
        ),
        advantages=(
            "Guaranteed O(n log n) worst-case time complexity.",
            "In-place sorting requiring strictly O(1) auxiliary space.",
            "Does not rely on recursion; safe against stack overflow on massive inputs.",
            "Minimal auxiliary memory compared to MergeSort."
        ),
        disadvantages=(
            "Unstable sort.",
            "Poor cache performance due to jumping indices (2i + 1, 2i + 2).",
            "In practice, typically 2-3x slower than an optimized QuickSort."
        )
    )

    @property
    def metadata(self) -> AlgorithmMetadata:
        return self._METADATA

    def _heap_compare(self, val_child: int, val_parent: int, order: SortOrder) -> bool:
        if order == SortOrder.ASCENDING:
            return val_child > val_parent
        return val_child < val_parent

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

        def _sift_down(heap_size: int, root: int) -> None:
            extreme = root
            left = 2 * root + 1
            right = 2 * root + 2

            if left < heap_size:
                tracker.count_comparison()
                tracker.count_access(2)
                if self._heap_compare(data[left], data[extreme], order):
                    extreme = left

            if right < heap_size:
                tracker.count_comparison()
                tracker.count_access(2)
                if self._heap_compare(data[right], data[extreme], order):
                    extreme = right

            if extreme != root:
                data[root], data[extreme] = data[extreme], data[root]
                tracker.count_swap()
                tracker.count_write(2)
                _sift_down(heap_size, extreme)

        for i in range(n // 2 - 1, -1, -1):
            _sift_down(n, i)

        for i in range(n - 1, 0, -1):
            data[0], data[i] = data[i], data[0]
            tracker.count_swap()
            tracker.count_write(2)
            _sift_down(i, 0)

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

        yield SortEvent(EventType.STEP_INFO, description=f"Building binary heap structure ({order.value}).")

        def _generator_sift_down(heap_size: int, root: int) -> Generator[SortEvent, None, None]:
            extreme = root
            left = 2 * root + 1
            right = 2 * root + 2

            if left < heap_size:
                yield SortEvent(
                    EventType.COMPARE,
                    indices=(left, extreme),
                    values=(data[left], data[extreme]),
                    description=f"Checking left child {data[left]} against node {data[extreme]}."
                )
                if self._heap_compare(data[left], data[extreme], order):
                    extreme = left

            if right < heap_size:
                yield SortEvent(
                    EventType.COMPARE,
                    indices=(right, extreme),
                    values=(data[right], data[extreme]),
                    description=f"Checking right child {data[right]} against node {data[extreme]}."
                )
                if self._heap_compare(data[right], data[extreme], order):
                    extreme = right

            if extreme != root:
                data[root], data[extreme] = data[extreme], data[root]
                yield SortEvent(
                    EventType.SWAP,
                    indices=(root, extreme),
                    values=(data[root], data[extreme]),
                    description=f"Sifted extreme element {data[root]} up to node {root}."
                )
                yield from _generator_sift_down(heap_size, extreme)

        for i in range(n // 2 - 1, -1, -1):
            yield from _generator_sift_down(n, i)

        yield SortEvent(EventType.STEP_INFO, description="Binary heap construction complete. Extracting root elements.")

        for i in range(n - 1, 0, -1):
            data[0], data[i] = data[i], data[0]
            yield SortEvent(
                EventType.SWAP,
                indices=(0, i),
                values=(data[0], data[i]),
                description=f"Extracted root {data[i]} to index {i}."
            )
            yield SortEvent(
                EventType.MARK_SORTED,
                indices=(i,),
                values=(data[i],),
                description=f"Index {i} locked in sorted position."
            )
            yield from _generator_sift_down(i, 0)

        yield SortEvent(
            EventType.MARK_SORTED,
            indices=(0,),
            values=(data[0],),
            description="First index locked in sorted position."
        )
        yield SortEvent(EventType.COMPLETE, description="Heap Sort completed.")

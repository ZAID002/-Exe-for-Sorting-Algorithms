"""
Metrics tracking engine for measuring sorting operations and performance.
Designed for high accuracy, minimal overhead, and rigorous separation of execution from visualization.
"""
from dataclasses import dataclass
import time
from typing import Optional


@dataclass(frozen=True)
class SortMetrics:
    """Immutable snapshot of algorithm performance metrics."""
    comparisons: int = 0
    swaps: int = 0
    writes: int = 0
    accesses: int = 0
    max_recursion_depth: int = 0
    peak_aux_memory_items: int = 0
    elapsed_time_sec: float = 0.0

    @property
    def total_operations(self) -> int:
        """Total active mutating or comparing operations performed."""
        return self.comparisons + self.swaps + self.writes

    def to_dict(self) -> dict:
        return {
            "comparisons": self.comparisons,
            "swaps": self.swaps,
            "writes": self.writes,
            "accesses": self.accesses,
            "max_recursion_depth": self.max_recursion_depth,
            "peak_aux_memory_items": self.peak_aux_memory_items,
            "elapsed_time_sec": self.elapsed_time_sec,
            "total_operations": self.total_operations,
        }


class MetricsTracker:
    """
    Lightweight, high-resolution operation counter and timer.
    Used during both interactive execution and high-speed benchmark runs.
    """
    __slots__ = (
        "_comparisons",
        "_swaps",
        "_writes",
        "_accesses",
        "_current_depth",
        "_max_depth",
        "_peak_aux_items",
        "_start_time_ns",
        "_end_time_ns",
        "_is_running"
    )

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        """Resets all metric counters and timer to zero."""
        self._comparisons: int = 0
        self._swaps: int = 0
        self._writes: int = 0
        self._accesses: int = 0
        self._current_depth: int = 0
        self._max_depth: int = 0
        self._peak_aux_items: int = 0
        self._start_time_ns: int = 0
        self._end_time_ns: int = 0
        self._is_running: bool = False

    def start_timer(self) -> None:
        """Starts the high-resolution nanosecond timer."""
        self._start_time_ns = time.perf_counter_ns()
        self._end_time_ns = 0
        self._is_running = True

    def stop_timer(self) -> float:
        """Stops the timer and returns elapsed seconds."""
        if self._is_running:
            self._end_time_ns = time.perf_counter_ns()
            self._is_running = False
        return self.elapsed_seconds

    @property
    def elapsed_seconds(self) -> float:
        """Returns elapsed wall-clock time in seconds."""
        if self._is_running:
            now_ns = time.perf_counter_ns()
            return (now_ns - self._start_time_ns) / 1e9
        if self._end_time_ns > self._start_time_ns:
            return (self._end_time_ns - self._start_time_ns) / 1e9
        return 0.0

    @property
    def comparisons(self) -> int:
        return self._comparisons

    @property
    def swaps(self) -> int:
        return self._swaps

    @property
    def writes(self) -> int:
        return self._writes

    @property
    def accesses(self) -> int:
        return self._accesses

    @property
    def max_recursion_depth(self) -> int:
        return self._max_depth

    @property
    def peak_aux_memory_items(self) -> int:
        return self._peak_aux_items

    # --- Operation Incrementors ---

    def count_comparison(self, n: int = 1) -> None:
        """Records one or more element comparisons."""
        self._comparisons += n

    def count_swap(self, n: int = 1) -> None:
        """Records one or more element swaps."""
        self._swaps += n

    def count_write(self, n: int = 1) -> None:
        """Records an overwrite / assignment operation."""
        self._writes += n

    def count_access(self, n: int = 1) -> None:
        """Records an element access / read."""
        self._accesses += n

    def enter_recursion(self) -> None:
        """Increment current recursion depth and track maximum."""
        self._current_depth += 1
        if self._current_depth > self._max_depth:
            self._max_depth = self._current_depth

    def exit_recursion(self) -> None:
        """Decrement current recursion depth."""
        if self._current_depth > 0:
            self._current_depth -= 1

    def track_aux_memory(self, items_count: int) -> None:
        """Tracks peak auxiliary memory usage in element count."""
        if items_count > self._peak_aux_items:
            self._peak_aux_items = items_count

    def snapshot(self) -> SortMetrics:
        """Returns an immutable snapshot of all metrics recorded up to this instant."""
        return SortMetrics(
            comparisons=self._comparisons,
            swaps=self._swaps,
            writes=self._writes,
            accesses=self._accesses,
            max_recursion_depth=self._max_depth,
            peak_aux_memory_items=self._peak_aux_items,
            elapsed_time_sec=self.elapsed_seconds,
        )

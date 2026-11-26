"""
High-resolution Benchmark and Performance Analysis Service for SortLab.
Measures execution time in nanoseconds via time.perf_counter_ns(),
counts comparisons, swaps, writes, recursion depth, and peak allocated memory.
Guarantees strict exclusion of GUI animation overhead.
"""
import time
import tracemalloc
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Any

from sortlab.core.algorithms.base import BaseSortAlgorithm
from sortlab.core.dataset import DatasetGenerator
from sortlab.core.tracker import MetricsTracker, SortMetrics
from sortlab.utils.constants import SortOrder, DistributionType
from sortlab.utils.logger import get_logger

logger = get_logger("BenchmarkService")


@dataclass(frozen=True)
class BenchmarkResult:
    """Consolidated record of a single algorithm benchmark execution."""
    algorithm_id: str
    algorithm_name: str
    dataset_size: int
    distribution: str
    order: str
    elapsed_time_sec: float
    elapsed_time_ns: int
    comparisons: int
    swaps: int
    writes: int
    accesses: int
    total_operations: int
    max_recursion_depth: int
    peak_aux_memory_items: int
    memory_peak_bytes: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "algorithm_id": self.algorithm_id,
            "algorithm_name": self.algorithm_name,
            "dataset_size": self.dataset_size,
            "distribution": self.distribution,
            "order": self.order,
            "elapsed_time_sec": self.elapsed_time_sec,
            "elapsed_time_ns": self.elapsed_time_ns,
            "comparisons": self.comparisons,
            "swaps": self.swaps,
            "writes": self.writes,
            "accesses": self.accesses,
            "total_operations": self.total_operations,
            "max_recursion_depth": self.max_recursion_depth,
            "peak_aux_memory_items": self.peak_aux_memory_items,
            "memory_peak_bytes": self.memory_peak_bytes,
        }


class BenchmarkService:
    """
    Executes raw, un-throttled sorting runs in pure algorithm mode (no UI events).
    Captures exact CPU wall-clock nanoseconds, exact operation counts, and memory deltas.
    """

    @staticmethod
    def run_single_benchmark(
        algorithm: BaseSortAlgorithm,
        data: List[int],
        order: SortOrder = SortOrder.ASCENDING,
        warmup: bool = False
    ) -> BenchmarkResult:
        """
        Executes an isolated high-precision benchmark run on a copy of data.
        """
        input_copy = list(data)
        tracker = MetricsTracker()

        # Optional warmup to warm CPU caches
        if warmup and len(input_copy) <= 500:
            algorithm.sort(list(input_copy), order=order, tracker=MetricsTracker())

        # Start tracemalloc to measure memory delta
        tracemalloc.start()
        start_ns = time.perf_counter_ns()

        # Execute pure algorithm pass
        sorted_output, metrics = algorithm.sort(input_copy, order=order, tracker=tracker)

        end_ns = time.perf_counter_ns()
        current_mem, peak_mem = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        elapsed_ns = max(0, end_ns - start_ns)
        elapsed_sec = elapsed_ns / 1e9

        result = BenchmarkResult(
            algorithm_id=algorithm.id.value,
            algorithm_name=algorithm.name,
            dataset_size=len(data),
            distribution="Custom" if len(data) > 0 else "Empty",
            order=order.value,
            elapsed_time_sec=elapsed_sec,
            elapsed_time_ns=elapsed_ns,
            comparisons=metrics.comparisons,
            swaps=metrics.swaps,
            writes=metrics.writes,
            accesses=metrics.accesses,
            total_operations=metrics.total_operations,
            max_recursion_depth=metrics.max_recursion_depth,
            peak_aux_memory_items=metrics.peak_aux_memory_items,
            memory_peak_bytes=peak_mem
        )

        logger.info(
            f"Benchmark {algorithm.name}: N={len(data)}, time={elapsed_sec*1000:.3f}ms, "
            f"comparisons={metrics.comparisons:,}, swaps={metrics.swaps:,}, writes={metrics.writes:,}"
        )
        return result

    @staticmethod
    def run_multi_size_benchmark(
        algorithm: BaseSortAlgorithm,
        sizes: List[int],
        distribution: DistributionType = DistributionType.RANDOM,
        order: SortOrder = SortOrder.ASCENDING
    ) -> List[BenchmarkResult]:
        """Runs performance benchmarks across varied N sizes for complexity curve plotting."""
        results: List[BenchmarkResult] = []
        for n in sizes:
            data = DatasetGenerator.generate(size=n, distribution=distribution)
            res = BenchmarkService.run_single_benchmark(algorithm, data, order=order, warmup=True)
            results.append(res)
        return results

"""
Algorithm Comparison Service for SortLab.
Coordinates fair, multi-algorithm benchmark comparisons using identical copies of data.
Excludes UI animation overhead and identifies the fastest and most operationally efficient algorithms.
"""
from dataclasses import dataclass
from typing import Dict, List, Optional

from sortlab.core.algorithms.base import BaseSortAlgorithm
from sortlab.services.benchmark_service import BenchmarkService, BenchmarkResult
from sortlab.utils.constants import SortOrder
from sortlab.utils.logger import get_logger

logger = get_logger("ComparisonService")


@dataclass(frozen=True)
class ComparisonReport:
    """Consolidated findings of a multi-algorithm fair comparison experiment."""
    results: List[BenchmarkResult]
    fastest: BenchmarkResult
    most_efficient: BenchmarkResult
    hardware_note: str

    def to_dict(self) -> dict:
        return {
            "results": [r.to_dict() for r in self.results],
            "fastest": self.fastest.to_dict(),
            "most_efficient": self.most_efficient.to_dict(),
            "hardware_note": self.hardware_note,
        }


class ComparisonService:
    """
    Executes fair comparison experiments across 2 or more algorithms
    under strictly identical hardware and memory conditions.
    """

    @staticmethod
    def compare(
        algorithms: List[BaseSortAlgorithm],
        dataset: List[int],
        order: SortOrder = SortOrder.ASCENDING
    ) -> ComparisonReport:
        """
        Executes benchmarks for each algorithm on an independent deep copy of dataset.
        Returns a ComparisonReport highlighting the fastest and most efficient algorithms.
        """
        if not algorithms:
            raise ValueError("At least one algorithm must be selected for comparison.")

        results: List[BenchmarkResult] = []

        for algo in algorithms:
            # Pass a fresh, isolated copy of the dataset
            data_clone = list(dataset)
            res = BenchmarkService.run_single_benchmark(algo, data_clone, order=order, warmup=True)
            results.append(res)

        # Identify fastest by wall-clock time
        fastest = min(results, key=lambda r: r.elapsed_time_ns)

        # Identify most efficient by total operations (comparisons + swaps + writes)
        most_efficient = min(results, key=lambda r: r.total_operations)

        note = (
            "⚠️ Hardware & Input Sensitivity Note: Measured runtimes reflect raw CPU execution on this system. "
            "Actual timings depend on CPU frequency, cache locality, memory bandwidth, "
            "and input data characteristics (e.g. initial sortedness, duplicate ratios)."
        )

        logger.info(
            f"Comparison completed for {len(algorithms)} algorithms. "
            f"Fastest: {fastest.algorithm_name} ({fastest.elapsed_time_sec*1000:.3f} ms), "
            f"Most Efficient: {most_efficient.algorithm_name} ({most_efficient.total_operations:,} ops)."
        )

        return ComparisonReport(
            results=results,
            fastest=fastest,
            most_efficient=most_efficient,
            hardware_note=note
        )

"""
Complexity Growth Benchmarking Service and QThread Worker for SortLab.
Runs multi-algorithm, multi-size benchmarks with multiple repetitions in a background thread,
calculating mean/median runtimes, operation metrics, and exporting raw data to CSV.
"""
import csv
import math
import statistics
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from PySide6.QtCore import QObject, QThread, Signal

from sortlab.core.algorithms.base import BaseSortAlgorithm
from sortlab.core.dataset import DatasetGenerator
from sortlab.core.tracker import MetricsTracker
from sortlab.utils.constants import DistributionType, SortOrder
from sortlab.utils.logger import get_logger

logger = get_logger("GrowthService")


@dataclass
class GrowthRunResult:
    """Benchmark result aggregated across multiple repetitions for one algorithm and one dataset size."""
    algorithm_id: str
    algorithm_name: str
    dataset_size: int
    distribution: str
    order: str
    repetitions: int
    raw_times_sec: List[float] = field(default_factory=list)
    mean_time_sec: float = 0.0
    median_time_sec: float = 0.0
    min_time_sec: float = 0.0
    max_time_sec: float = 0.0
    std_dev_time_sec: float = 0.0
    mean_comparisons: float = 0.0
    mean_swaps: float = 0.0
    mean_writes: float = 0.0
    mean_total_operations: float = 0.0

    def to_csv_row(self) -> List[str]:
        return [
            self.algorithm_name,
            self.algorithm_id,
            str(self.dataset_size),
            self.distribution,
            self.order,
            str(self.repetitions),
            f"{self.mean_time_sec:.9f}",
            f"{self.median_time_sec:.9f}",
            f"{self.min_time_sec:.9f}",
            f"{self.max_time_sec:.9f}",
            f"{self.std_dev_time_sec:.9f}",
            f"{self.mean_comparisons:.1f}",
            f"{self.mean_swaps:.1f}",
            f"{self.mean_writes:.1f}",
            f"{self.mean_total_operations:.1f}",
        ]


class GrowthBenchmarkWorker(QThread):
    """
    Background QThread executing empirical growth benchmarks without freezing Qt GUI.
    Supports live progress reporting, instant cancellation, and repetition statistics.
    """
    progress = Signal(int, int, str)          # (current_step, total_steps, status_text)
    point_completed = Signal(object)          # (GrowthRunResult)
    benchmark_completed = Signal(list)        # (List[GrowthRunResult])
    benchmark_cancelled = Signal()
    benchmark_error = Signal(str)

    def __init__(
        self,
        algorithms: List[BaseSortAlgorithm],
        sizes: List[int],
        distribution: DistributionType = DistributionType.RANDOM,
        order: SortOrder = SortOrder.ASCENDING,
        repetitions: int = 3,
        parent: Optional[QObject] = None
    ) -> None:
        super().__init__(parent)
        self.algorithms = list(algorithms)
        self.sizes = sorted(list(sizes))
        self.distribution = distribution
        self.order = order
        self.repetitions = max(1, repetitions)
        self._is_cancelled = False

    def cancel(self) -> None:
        """Signals worker to abort after the current atomic repetition."""
        self._is_cancelled = True
        logger.info("Cancellation requested for GrowthBenchmarkWorker.")

    def run(self) -> None:
        """Executes the benchmark matrix across algorithms and sizes."""
        results: List[GrowthRunResult] = []
        total_steps = len(self.algorithms) * len(self.sizes)
        step = 0

        logger.info(
            f"Starting growth benchmark: {len(self.algorithms)} algos, {len(self.sizes)} sizes, "
            f"{self.repetitions} reps, dist={self.distribution.name}."
        )

        try:
            for algo in self.algorithms:
                # Check if algorithm is O(n^2)
                is_quadratic = "n²" in algo.metadata.avg_case.value

                for n in self.sizes:
                    if self._is_cancelled:
                        self.benchmark_cancelled.emit()
                        return

                    step += 1
                    status_msg = f"Testing {algo.name} on N={n:,} ({step}/{total_steps})..."
                    self.progress.emit(step, total_steps, status_msg)

                    # Safety guard: Skip N >= 20,000 for O(n^2) algorithms to prevent multi-minute freezes
                    if is_quadratic and n > 25000:
                        logger.warning(f"Skipping O(n²) {algo.name} for N={n} to prevent prolonged execution.")
                        continue

                    # Run repetitions
                    times: List[float] = []
                    comps_list: List[int] = []
                    swaps_list: List[int] = []
                    writes_list: List[int] = []
                    ops_list: List[int] = []

                    # If large size and quadratic, run 1 rep for safety
                    reps_to_run = 1 if (is_quadratic and n >= 10000) else self.repetitions

                    for rep in range(reps_to_run):
                        if self._is_cancelled:
                            self.benchmark_cancelled.emit()
                            return

                        # Generate unique reproducible dataset for this repetition
                        test_data = DatasetGenerator.generate(
                            size=n,
                            distribution=self.distribution,
                            seed=rep * 1000 + n
                        )

                        tracker = MetricsTracker()
                        # High-resolution time measurement
                        t0 = time.perf_counter_ns()
                        _, metrics = algo.sort(test_data, order=self.order, tracker=tracker)
                        t1 = time.perf_counter_ns()

                        elapsed_sec = max(0, t1 - t0) / 1e9
                        times.append(elapsed_sec)
                        comps_list.append(metrics.comparisons)
                        swaps_list.append(metrics.swaps)
                        writes_list.append(metrics.writes)
                        ops_list.append(metrics.total_operations)

                    # Aggregate metrics
                    mean_t = statistics.mean(times)
                    median_t = statistics.median(times)
                    min_t = min(times)
                    max_t = max(times)
                    std_t = statistics.stdev(times) if len(times) > 1 else 0.0

                    mean_c = statistics.mean(comps_list)
                    mean_s = statistics.mean(swaps_list)
                    mean_w = statistics.mean(writes_list)
                    mean_ops = statistics.mean(ops_list)

                    point_res = GrowthRunResult(
                        algorithm_id=algo.id.value,
                        algorithm_name=algo.name,
                        dataset_size=n,
                        distribution=self.distribution.value,
                        order=self.order.value,
                        repetitions=len(times),
                        raw_times_sec=times,
                        mean_time_sec=mean_t,
                        median_time_sec=median_t,
                        min_time_sec=min_t,
                        max_time_sec=max_t,
                        std_dev_time_sec=std_t,
                        mean_comparisons=mean_c,
                        mean_swaps=mean_s,
                        mean_writes=mean_w,
                        mean_total_operations=mean_ops,
                    )

                    results.append(point_res)
                    self.point_completed.emit(point_res)

            if not self._is_cancelled:
                self.progress.emit(total_steps, total_steps, "Benchmark completed successfully!")
                self.benchmark_completed.emit(results)
            else:
                self.benchmark_cancelled.emit()

        except Exception as e:
            logger.error(f"Error during growth benchmark: {e}", exc_info=True)
            self.benchmark_error.emit(str(e))


class GrowthService:
    """Service wrapper for complexity growth experiments and CSV export."""

    @staticmethod
    def export_to_csv(filepath: str, results: List[GrowthRunResult]) -> bool:
        """Exports raw benchmark results matrix to a CSV file."""
        if not results:
            return False

        headers = [
            "Algorithm", "Algorithm_ID", "Dataset_Size", "Distribution", "Order", "Repetitions",
            "Mean_Time_Sec", "Median_Time_Sec", "Min_Time_Sec", "Max_Time_Sec", "StdDev_Time_Sec",
            "Mean_Comparisons", "Mean_Swaps", "Mean_Writes", "Mean_Total_Operations"
        ]

        try:
            with open(filepath, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                for res in results:
                    writer.writerow(res.to_csv_row())
            logger.info(f"Exported {len(results)} growth benchmark records to {filepath}.")
            return True
        except Exception as e:
            logger.error(f"Failed to export CSV: {e}", exc_info=True)
            return False

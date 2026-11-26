"""
Unit tests for BenchmarkService, PerformanceAnalyzer, and AlgorithmMetadata.
Verifies high-resolution timing, operations counting, recursion depth detection,
and completeness of all 8 theoretical traits across all 9 algorithms.
"""
import pytest
from sortlab.core.registry import AlgorithmRegistry
from sortlab.services.benchmark_service import BenchmarkService, BenchmarkResult
from sortlab.utils.constants import SortOrder, AlgorithmId


@pytest.mark.parametrize("algo", AlgorithmRegistry.get_all(), ids=lambda a: a.name)
def test_single_benchmark_execution_and_metrics(algo):
    """Tests high-resolution non-visual benchmarking for all 9 algorithms."""
    data = [42, -15, 88, 3, 0, -99, 120, 15, -4, 50, 77, -20]
    res: BenchmarkResult = BenchmarkService.run_single_benchmark(algo, data, order=SortOrder.ASCENDING)

    # 1. Timing verified
    assert res.elapsed_time_ns >= 0
    assert res.elapsed_time_sec >= 0.0
    assert res.dataset_size == len(data)

    # 2. Operations metrics
    assert res.total_operations >= 0
    assert res.writes >= 0

    # 3. Non-comparison sorts must have 0 pairwise element comparisons
    if algo.id in (AlgorithmId.COUNTING, AlgorithmId.RADIX):
        assert res.comparisons == 0
        assert res.writes > 0
    else:
        assert res.comparisons > 0

    # 4. Recursion depth verified for recursive algorithms
    if algo.id in (AlgorithmId.MERGE, AlgorithmId.QUICK):
        assert res.max_recursion_depth > 0
    else:
        assert res.max_recursion_depth == 0

    # 5. Memory tracking verified
    assert res.memory_peak_bytes > 0


@pytest.mark.parametrize("algo", AlgorithmRegistry.get_all(), ids=lambda a: a.name)
def test_all_8_theoretical_traits_present(algo):
    """Verifies that all 8 theoretical traits are explicitly defined and valid."""
    meta = algo.metadata

    # 1. Best Case Time
    assert meta.best_case is not None and len(meta.best_case.value) > 0
    # 2. Average Case Time
    assert meta.avg_case is not None and len(meta.avg_case.value) > 0
    # 3. Worst Case Time
    assert meta.worst_case is not None and len(meta.worst_case.value) > 0
    # 4. Auxiliary Space Complexity
    assert meta.space_complexity is not None and len(meta.space_complexity.value) > 0
    # 5. Stability
    assert isinstance(meta.is_stable, bool)
    # 6. In-Place
    assert isinstance(meta.is_in_place, bool)
    # 7. Comparison-Based
    assert isinstance(meta.is_comparison_based, bool)
    # 8. Adaptive
    assert isinstance(meta.is_adaptive, bool)

    # Check pedagogical descriptions and lists
    assert len(meta.complexity_explanation) > 10
    assert len(meta.pseudocode) > 10
    assert len(meta.advantages) >= 2
    assert len(meta.disadvantages) >= 2


def test_multi_size_benchmark_growth():
    """Tests that multi-size benchmark correctly measures across sizes."""
    algo = AlgorithmRegistry.get(AlgorithmId.QUICK)
    sizes = [20, 50, 100]
    results = BenchmarkService.run_multi_size_benchmark(algo, sizes)

    assert len(results) == 3
    assert [r.dataset_size for r in results] == sizes
    for r in results:
        assert r.elapsed_time_ns > 0

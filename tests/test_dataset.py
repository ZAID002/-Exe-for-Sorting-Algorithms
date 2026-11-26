"""
Unit tests for DatasetGenerator, inversion counting, and distribution analysis.
"""
from sortlab.utils.constants import DistributionType, SortOrder
from sortlab.core.dataset import (
    DatasetGenerator,
    count_inversions,
    calculate_entropy,
    is_sorted,
    get_dataset_summary,
)


def test_generator_sizes_and_bounds():
    for dist in DistributionType:
        data = DatasetGenerator.generate(size=50, distribution=dist, min_val=10, max_val=100)
        assert len(data) == 50
        assert all(10 <= x <= 100 for x in data)


def test_generator_deterministic_seed():
    data1 = DatasetGenerator.generate(size=30, distribution=DistributionType.RANDOM, seed=12345)
    data2 = DatasetGenerator.generate(size=30, distribution=DistributionType.RANDOM, seed=12345)
    assert data1 == data2


def test_generator_already_sorted():
    data = DatasetGenerator.generate(size=40, distribution=DistributionType.ALREADY_SORTED)
    assert is_sorted(data, SortOrder.ASCENDING)
    assert count_inversions(data) == 0


def test_generator_reversed():
    data = DatasetGenerator.generate(size=40, distribution=DistributionType.REVERSED)
    assert is_sorted(data, SortOrder.DESCENDING)
    expected_inv = 40 * 39 // 2
    assert count_inversions(data) == expected_inv


def test_generator_nearly_sorted():
    data = DatasetGenerator.generate(size=50, distribution=DistributionType.NEARLY_SORTED, seed=42)
    inv = count_inversions(data)
    total_possible = 50 * 49 // 2
    # Inversions should be relatively small (less than 20% of max possible)
    assert 0 < inv < total_possible * 0.20


def test_generator_few_unique():
    data = DatasetGenerator.generate(size=100, distribution=DistributionType.FEW_UNIQUE, seed=42)
    assert len(set(data)) <= 5


def test_count_inversions_known_cases():
    assert count_inversions([]) == 0
    assert count_inversions([42]) == 0
    assert count_inversions([1, 2, 3, 4, 5]) == 0
    assert count_inversions([5, 4, 3, 2, 1]) == 10
    # [2, 4, 1, 3, 5] -> (2,1), (4,1), (4,3) => 3 inversions
    assert count_inversions([2, 4, 1, 3, 5]) == 3


def test_calculate_entropy():
    # Identical elements have 0 entropy
    assert calculate_entropy([5, 5, 5, 5, 5]) == 0.0
    # High diversity has positive entropy
    ent = calculate_entropy(list(range(64)))
    assert abs(ent - 6.0) <= 0.01


def test_is_sorted():
    assert is_sorted([]) is True
    assert is_sorted([10]) is True
    assert is_sorted([1, 2, 2, 3], SortOrder.ASCENDING) is True
    assert is_sorted([3, 2, 2, 1], SortOrder.ASCENDING) is False
    assert is_sorted([3, 2, 2, 1], SortOrder.DESCENDING) is True
    assert is_sorted([1, 2, 3], SortOrder.DESCENDING) is False


def test_get_dataset_summary():
    summary = get_dataset_summary([3, 1, 4, 1, 5, 9, 2, 6])
    assert summary["size"] == 8
    assert summary["min"] == 1
    assert summary["max"] == 9
    assert summary["unique_count"] == 7
    assert summary["is_sorted_asc"] is False
    assert summary["inversions"] > 0

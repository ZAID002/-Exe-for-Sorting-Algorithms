"""
Shared pytest fixtures for SortLab testing.
"""
import pytest
from typing import List


@pytest.fixture
def sample_small_array() -> List[int]:
    return [42, 17, 89, 5, 23, 64, 1, 99, 31, 50]


@pytest.fixture
def sample_sorted_array() -> List[int]:
    return [1, 5, 10, 15, 20, 25, 30, 35, 40, 50]


@pytest.fixture
def sample_reversed_array() -> List[int]:
    return [50, 40, 35, 30, 25, 20, 15, 10, 5, 1]


@pytest.fixture
def sample_duplicate_array() -> List[int]:
    return [7, 3, 7, 7, 3, 2, 9, 2, 7, 3]


@pytest.fixture
def edge_case_arrays() -> dict:
    return {
        "empty": [],
        "single": [42],
        "two_sorted": [10, 20],
        "two_reversed": [20, 10],
        "all_identical": [5, 5, 5, 5, 5, 5],
        "negative_numbers": [-10, 5, -3, 0, 15, -20, 8]
    }

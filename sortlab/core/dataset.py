"""
Dataset generation, distribution modeling, and statistical analysis tools for SortLab.
"""
import math
import random
from typing import Dict, List, Optional, Tuple, Any

from sortlab.utils.constants import DistributionType, SortOrder, DEFAULT_MIN_VAL, DEFAULT_MAX_VAL


class DatasetGenerator:
    """
    Factory for producing controlled benchmark and visualizer datasets with reproducible seeds.
    """

    @staticmethod
    def generate(
        size: int,
        distribution: DistributionType = DistributionType.RANDOM,
        min_val: int = DEFAULT_MIN_VAL,
        max_val: int = DEFAULT_MAX_VAL,
        seed: Optional[int] = None
    ) -> List[int]:
        """Generates a dataset of the specified size and distribution."""
        if size <= 0:
            return []

        rng = random.Random(seed)

        if distribution == DistributionType.RANDOM:
            return [rng.randint(min_val, max_val) for _ in range(size)]

        elif distribution == DistributionType.ALREADY_SORTED:
            # Evenly spaced or linearly increasing
            step = max(1, (max_val - min_val) // max(1, size))
            data = [min(max_val, min_val + i * step) for i in range(size)]
            data.sort()
            return data

        elif distribution == DistributionType.REVERSED:
            step = max(1, (max_val - min_val) // max(1, size))
            data = [min(max_val, min_val + i * step) for i in range(size)]
            data.sort(reverse=True)
            return data

        elif distribution == DistributionType.NEARLY_SORTED:
            # Generate sorted array, then perform a small number of swaps (~5-10% of elements)
            step = max(1, (max_val - min_val) // max(1, size))
            data = [min(max_val, min_val + i * step) for i in range(size)]
            data.sort()
            num_swaps = max(1, int(size * 0.08))
            for _ in range(num_swaps):
                i = rng.randint(0, size - 1)
                # Swap with a neighbor within distance of 1 to 3
                offset = rng.choice([-2, -1, 1, 2])
                j = max(0, min(size - 1, i + offset))
                data[i], data[j] = data[j], data[i]
            return data

        elif distribution == DistributionType.FEW_UNIQUE:
            # Select 3 to 5 discrete values within bounds
            num_unique = min(5, max(2, size // 4))
            step = (max_val - min_val) // (num_unique + 1)
            choices = [min_val + (i + 1) * step for i in range(num_unique)]
            return [rng.choice(choices) for _ in range(size)]

        elif distribution == DistributionType.GAUSSIAN:
            mean = (min_val + max_val) / 2.0
            std_dev = (max_val - min_val) / 6.0  # 99.7% of values fall within [min_val, max_val]
            data = []
            for _ in range(size):
                sample = rng.gauss(mean, std_dev)
                clamped = int(round(max(min_val, min(max_val, sample))))
                data.append(clamped)
            return data

        else:
            return [rng.randint(min_val, max_val) for _ in range(size)]


def count_inversions(data: List[int]) -> int:
    """
    Computes the total number of inversions in the array using an O(n log n) enhanced merge-sort.
    An inversion is a pair of indices (i, j) such that i < j and data[i] > data[j].
    """
    if len(data) <= 1:
        return 0

    arr = list(data)

    def _merge_and_count(left: int, mid: int, right: int) -> int:
        left_sub = arr[left:mid + 1]
        right_sub = arr[mid + 1:right + 1]
        i = j = 0
        k = left
        inv_count = 0

        while i < len(left_sub) and j < len(right_sub):
            if left_sub[i] <= right_sub[j]:
                arr[k] = left_sub[i]
                i += 1
            else:
                arr[k] = right_sub[j]
                inv_count += (len(left_sub) - i)
                j += 1
            k += 1

        while i < len(left_sub):
            arr[k] = left_sub[i]
            i += 1
            k += 1

        while j < len(right_sub):
            arr[k] = right_sub[j]
            j += 1
            k += 1

        return inv_count

    def _merge_sort_count(left: int, right: int) -> int:
        inv_count = 0
        if left < right:
            mid = (left + right) // 2
            inv_count += _merge_sort_count(left, mid)
            inv_count += _merge_sort_count(mid + 1, right)
            inv_count += _merge_and_count(left, mid, right)
        return inv_count

    return _merge_sort_count(0, len(arr) - 1)


def calculate_entropy(data: List[int]) -> float:
    """
    Calculates the Shannon entropy of value occurrences in bits.
    Higher entropy indicates more disorder/randomness.
    """
    if not data:
        return 0.0

    counts: Dict[int, int] = {}
    for x in data:
        counts[x] = counts.get(x, 0) + 1

    total = len(data)
    entropy = 0.0
    for count in counts.values():
        p = count / total
        if p > 0:
            entropy -= p * math.log2(p)

    return round(entropy, 4)


def is_sorted(data: List[int], order: SortOrder = SortOrder.ASCENDING) -> bool:
    """Checks whether an array is strictly sorted according to the given order."""
    if len(data) <= 1:
        return True

    if order == SortOrder.ASCENDING:
        return all(data[i] <= data[i + 1] for i in range(len(data) - 1))
    else:
        return all(data[i] >= data[i + 1] for i in range(len(data) - 1))


def get_dataset_summary(data: List[int]) -> Dict[str, Any]:
    """Generates a comprehensive statistical profile of a dataset."""
    if not data:
        return {
            "size": 0,
            "min": 0,
            "max": 0,
            "mean": 0.0,
            "median": 0.0,
            "unique_count": 0,
            "inversions": 0,
            "entropy": 0.0,
            "is_sorted_asc": True,
            "is_sorted_desc": True,
        }

    sorted_copy = sorted(data)
    n = len(data)
    median_val = (
        sorted_copy[n // 2]
        if n % 2 != 0
        else (sorted_copy[n // 2 - 1] + sorted_copy[n // 2]) / 2.0
    )

    return {
        "size": n,
        "min": min(data),
        "max": max(data),
        "mean": round(sum(data) / n, 2),
        "median": median_val,
        "unique_count": len(set(data)),
        "inversions": count_inversions(data),
        "entropy": calculate_entropy(data),
        "is_sorted_asc": is_sorted(data, SortOrder.ASCENDING),
        "is_sorted_desc": is_sorted(data, SortOrder.DESCENDING),
    }

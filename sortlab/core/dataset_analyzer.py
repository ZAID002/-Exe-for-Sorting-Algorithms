"""
Dataset Analyzer and Mathematical Disorder Profiler for SortLab.
Computes inversion counts, Shannon entropy, sortedness percentages, and distribution histograms.
"""
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Any
import numpy as np

from sortlab.core.dataset import count_inversions, calculate_entropy, is_sorted
from sortlab.utils.constants import SortOrder


@dataclass(frozen=True)
class DatasetProfile:
    """Statistical and disorder profile of a dataset."""
    size: int
    min_val: int
    max_val: int
    mean_val: float
    median_val: float
    std_dev: float
    inversion_count: int
    max_inversions: int
    inversion_ratio: float
    sortedness_pct: float
    entropy_bits: float
    unique_count: int
    duplicate_count: int
    mode_val: int
    mode_frequency: int
    is_sorted_asc: bool
    is_sorted_desc: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "size": self.size,
            "min": self.min_val,
            "max": self.max_val,
            "mean": self.mean_val,
            "median": self.median_val,
            "std_dev": self.std_dev,
            "inversions": self.inversion_count,
            "max_inversions": self.max_inversions,
            "inversion_ratio": self.inversion_ratio,
            "sortedness_pct": self.sortedness_pct,
            "entropy_bits": self.entropy_bits,
            "unique_count": self.unique_count,
            "duplicate_count": self.duplicate_count,
            "mode": self.mode_val,
            "mode_frequency": self.mode_frequency,
            "is_sorted_asc": self.is_sorted_asc,
            "is_sorted_desc": self.is_sorted_desc,
        }


class DatasetAnalyzer:
    """
    Mathematical and statistical disorder analysis engine for datasets.
    """

    @staticmethod
    def analyze(data: List[int]) -> DatasetProfile:
        """
        Performs comprehensive statistical, disorder, and entropy profiling on a dataset.
        """
        n = len(data)
        if n == 0:
            return DatasetProfile(
                size=0,
                min_val=0,
                max_val=0,
                mean_val=0.0,
                median_val=0.0,
                std_dev=0.0,
                inversion_count=0,
                max_inversions=0,
                inversion_ratio=0.0,
                sortedness_pct=100.0,
                entropy_bits=0.0,
                unique_count=0,
                duplicate_count=0,
                mode_val=0,
                mode_frequency=0,
                is_sorted_asc=True,
                is_sorted_desc=True,
            )

        min_val = min(data)
        max_val = max(data)
        mean_val = round(float(sum(data)) / n, 2)

        # Variance and Standard Deviation
        variance = sum((x - mean_val) ** 2 for x in data) / n
        std_dev = round(math.sqrt(variance), 2)

        # Median and Mode
        sorted_copy = sorted(data)
        if n % 2 != 0:
            median_val = float(sorted_copy[n // 2])
        else:
            median_val = (sorted_copy[n // 2 - 1] + sorted_copy[n // 2]) / 2.0

        freqs: Dict[int, int] = {}
        for x in data:
            freqs[x] = freqs.get(x, 0) + 1

        mode_val = max(freqs, key=freqs.get)
        mode_frequency = freqs[mode_val]
        unique_count = len(freqs)
        duplicate_count = n - unique_count

        # Inversions & Sortedness
        # For N elements, max inversions = N * (N - 1) / 2
        max_inv = (n * (n - 1)) // 2
        inv_count = count_inversions(data)
        inv_ratio = (inv_count / max_inv) if max_inv > 0 else 0.0
        sortedness_pct = round(max(0.0, min(100.0, (1.0 - inv_ratio) * 100.0)), 2)

        entropy = calculate_entropy(data)

        return DatasetProfile(
            size=n,
            min_val=min_val,
            max_val=max_val,
            mean_val=mean_val,
            median_val=round(median_val, 2),
            std_dev=std_dev,
            inversion_count=inv_count,
            max_inversions=max_inv,
            inversion_ratio=round(inv_ratio, 4),
            sortedness_pct=sortedness_pct,
            entropy_bits=entropy,
            unique_count=unique_count,
            duplicate_count=duplicate_count,
            mode_val=mode_val,
            mode_frequency=mode_frequency,
            is_sorted_asc=is_sorted(data, SortOrder.ASCENDING),
            is_sorted_desc=is_sorted(data, SortOrder.DESCENDING),
        )

    @staticmethod
    def get_histogram_bins(data: List[int], num_bins: int = 30) -> Tuple[np.ndarray, np.ndarray]:
        """
        Computes histogram bin edges and frequency counts for PyQtGraph plotting.
        Returns: (bin_centers, counts)
        """
        if not data:
            return np.array([]), np.array([])

        arr = np.array(data, dtype=float)
        # Avoid zero-width bin range if all elements identical
        min_v = float(np.min(arr))
        max_v = float(np.max(arr))
        if min_v == max_v:
            min_v -= 1.0
            max_v += 1.0

        bins = min(num_bins, max(5, len(np.unique(arr))))
        counts, edges = np.histogram(arr, bins=bins, range=(min_v, max_v))
        bin_centers = 0.5 * (edges[:-1] + edges[1:])
        return bin_centers, counts

    @staticmethod
    def get_dispersion_points(data: List[int], max_samples: int = 1500) -> Tuple[np.ndarray, np.ndarray]:
        """
        Downsamples dataset if necessary to provide high-performance PyQtGraph scatter/line coordinates.
        Returns: (x_indices, y_values)
        """
        n = len(data)
        if n == 0:
            return np.array([]), np.array([])

        if n <= max_samples:
            return np.arange(n), np.array(data)

        # Uniform downsampling
        step = n / max_samples
        indices = np.array([int(i * step) for i in range(max_samples)])
        values = np.array([data[idx] for idx in indices])
        return indices, values

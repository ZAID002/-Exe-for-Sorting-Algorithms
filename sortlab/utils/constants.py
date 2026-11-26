"""
Constants and Enums for SortLab.
"""
from enum import Enum, auto


class SortOrder(Enum):
    """Sorting direction."""
    ASCENDING = "ascending"
    DESCENDING = "descending"

    @property
    def label(self) -> str:
        return "Ascending (A → Z, 0 → 9)" if self == SortOrder.ASCENDING else "Descending (Z → A, 9 → 0)"

    @property
    def symbol(self) -> str:
        return "▲" if self == SortOrder.ASCENDING else "▼"


class DistributionType(Enum):
    """Input dataset distribution patterns."""
    RANDOM = "random"
    NEARLY_SORTED = "nearly_sorted"
    REVERSED = "reversed"
    ALREADY_SORTED = "already_sorted"
    FEW_UNIQUE = "few_unique"
    GAUSSIAN = "gaussian"

    @property
    def display_name(self) -> str:
        names = {
            DistributionType.RANDOM: "Random (Uniform)",
            DistributionType.NEARLY_SORTED: "Nearly Sorted (~90% sorted)",
            DistributionType.REVERSED: "Reversed (Worst Case)",
            DistributionType.ALREADY_SORTED: "Already Sorted (Best Case)",
            DistributionType.FEW_UNIQUE: "Few Unique (High Duplicates)",
            DistributionType.GAUSSIAN: "Gaussian (Normal Distribution)",
        }
        return names.get(self, self.value)


class ComplexityClass(Enum):
    """Theoretical Big-O Complexity Classes."""
    O_1 = "O(1)"
    O_LOG_N = "O(log n)"
    O_N = "O(n)"
    O_N_LOG_N = "O(n log n)"
    O_N_SQUARED = "O(n²)"
    O_N_PLUS_K = "O(n + k)"
    O_N_K = "O(n · k)"


class AlgorithmId(Enum):
    """Unique identifiers for all supported algorithms."""
    BUBBLE = "bubble_sort"
    SELECTION = "selection_sort"
    INSERTION = "insertion_sort"
    MERGE = "merge_sort"
    QUICK = "quick_sort"
    HEAP = "heap_sort"
    SHELL = "shell_sort"
    COUNTING = "counting_sort"
    RADIX = "radix_sort"


# Default limits and configuration
DEFAULT_ARRAY_SIZE = 50
MIN_ARRAY_SIZE = 5
MAX_ARRAY_SIZE = 2000
BENCHMARK_MAX_SIZE = 50000

DEFAULT_MIN_VAL = 5
DEFAULT_MAX_VAL = 500

DEFAULT_ANIMATION_DELAY_MS = 25
MIN_ANIMATION_DELAY_MS = 1
MAX_ANIMATION_DELAY_MS = 500

# Color palette tokens for visualizer states
VIS_COLORS_DARK = {
    "default": "#3b82f6",       # Primary Blue
    "comparing": "#f59e0b",     # Amber / Gold
    "swapping": "#ef4444",      # Red / Accent
    "overwriting": "#ec4899",   # Pink / Magenta
    "pivot": "#8b5cf6",         # Purple
    "sorted": "#10b981",        # Emerald Green
    "subarray": "#0284c7",      # Cyan
    "auxiliary": "#06b6d4",     # Light Cyan / Bucket
    "background": "#0f172a",    # Dark Slate
    "surface": "#1e293b",       # Slate surface
    "grid": "#334155",          # Border / Grid line
    "text": "#f8fafc"           # White text
}

VIS_COLORS_LIGHT = {
    "default": "#2563eb",       # Vivid Blue
    "comparing": "#d97706",     # Warm Amber
    "swapping": "#dc2626",      # Crimson
    "overwriting": "#db2777",   # Deep Pink
    "pivot": "#7c3aed",         # Deep Purple
    "sorted": "#059669",        # Forest Green
    "subarray": "#0284c7",      # Sky Blue
    "auxiliary": "#0891b2",     # Teal
    "background": "#f8fafc",    # Bright Light
    "surface": "#ffffff",       # Pure White
    "grid": "#e2e8f0",          # Light Gray
    "text": "#0f172a"           # Slate text
}

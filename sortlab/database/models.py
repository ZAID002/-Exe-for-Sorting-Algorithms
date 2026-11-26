"""
Data models for SortLab SQLite experiment history and benchmark persistence.
"""
from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass
class ExperimentRecord:
    """Represents a single persistent benchmark or visual sorting experiment run."""
    id: Optional[int] = None
    timestamp: str = ""
    algorithm_id: str = ""
    algorithm_name: str = ""
    dataset_size: int = 0
    dataset_type: str = "Random"
    sorting_order: str = "Ascending"
    execution_time_sec: float = 0.0
    comparisons: int = 0
    swaps: int = 0
    writes: int = 0
    theoretical_complexity: str = "O(n log n)"
    space_complexity: str = "O(1)"
    is_verified_correct: bool = True
    notes: str = ""

    @property
    def total_operations(self) -> int:
        return self.comparisons + self.swaps + self.writes

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "algorithm_id": self.algorithm_id,
            "algorithm_name": self.algorithm_name,
            "dataset_size": self.dataset_size,
            "dataset_type": self.dataset_type,
            "sorting_order": self.sorting_order,
            "execution_time_sec": self.execution_time_sec,
            "comparisons": self.comparisons,
            "swaps": self.swaps,
            "writes": self.writes,
            "theoretical_complexity": self.theoretical_complexity,
            "space_complexity": self.space_complexity,
            "is_verified_correct": self.is_verified_correct,
            "notes": self.notes,
        }

    @classmethod
    def from_row(cls, row: tuple) -> "ExperimentRecord":
        """Converts a SQLite SELECT row into an ExperimentRecord."""
        return cls(
            id=row[0],
            timestamp=row[1],
            algorithm_id=row[2],
            algorithm_name=row[3],
            dataset_size=row[4],
            dataset_type=row[5],
            sorting_order=row[6],
            execution_time_sec=row[7],
            comparisons=row[8],
            swaps=row[9],
            writes=row[10],
            theoretical_complexity=row[11],
            space_complexity=row[12],
            is_verified_correct=bool(row[13]),
            notes=row[14] if len(row) > 14 else ""
        )

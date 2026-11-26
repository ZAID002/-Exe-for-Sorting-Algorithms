"""
Event definitions and state snapshot data structures for SortLab.
Enables decoupled, fine-grained visualization and backward scrubbing.
"""
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Dict, List, Optional, Tuple, Any


class EventType(Enum):
    """Types of discrete operations yielded by sorting algorithms."""
    COMPARE = auto()         # Comparison between two elements
    SWAP = auto()            # Explicit swap between two elements
    OVERWRITE = auto()       # Writing a value to an array index
    ACCESS = auto()          # Reading an array index
    PIVOT_SELECT = auto()    # Selecting a pivot element (QuickSort)
    SUBARRAY_BOUNDS = auto() # Highlighting active partition or merge window [low, high]
    AUX_WRITE = auto()       # Writing to auxiliary / bucket storage (Counting, Radix, Merge)
    AUX_READ = auto()        # Reading from auxiliary / bucket storage
    MARK_SORTED = auto()     # Marking one or more indices as finalized in sorted position
    STEP_INFO = auto()       # Pedagogical status note explaining the current step
    COMPLETE = auto()        # Algorithm execution finished


@dataclass(frozen=True)
class SortEvent:
    """
    Immutable representation of an atomic sorting step.
    Yielded by algorithms in Visual Mode to instruct the UI visualizer.
    """
    event_type: EventType
    indices: Tuple[int, ...] = ()
    values: Tuple[int, ...] = ()
    description: str = ""
    line_number: Optional[int] = None
    aux_data: Optional[Dict[str, Any]] = None

    def __repr__(self) -> str:
        idx_str = f"indices={self.indices}" if self.indices else ""
        val_str = f"values={self.values}" if self.values else ""
        desc_str = f"'{self.description}'" if self.description else ""
        details = ", ".join(filter(None, [idx_str, val_str, desc_str]))
        return f"SortEvent({self.event_type.name}{', ' + details if details else ''})"


@dataclass
class ArraySnapshot:
    """
    Represents an exact state of the array and active highlights at a specific step.
    Stored in history buffer to allow instant, non-destructive step-backward navigation.
    """
    step_number: int
    data: List[int]
    highlight_states: Dict[int, str] = field(default_factory=dict)
    sorted_indices: set = field(default_factory=set)
    auxiliary_data: Optional[List[int]] = None
    description: str = ""
    line_number: Optional[int] = None
    comparisons: int = 0
    swaps: int = 0
    writes: int = 0

    def clone(self) -> 'ArraySnapshot':
        return ArraySnapshot(
            step_number=self.step_number,
            data=list(self.data),
            highlight_states=dict(self.highlight_states),
            sorted_indices=set(self.sorted_indices),
            auxiliary_data=list(self.auxiliary_data) if self.auxiliary_data is not None else None,
            description=self.description,
            line_number=self.line_number,
            comparisons=self.comparisons,
            swaps=self.swaps,
            writes=self.writes
        )

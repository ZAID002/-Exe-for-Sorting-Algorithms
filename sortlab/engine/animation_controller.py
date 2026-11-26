"""
Animation Controller Engine for SortLab.
Consumes discrete SortEvents from algorithms, maintains a bidirectional snapshot history
for forward and backward scrubbing, and drives playback using QTimer.
"""
from enum import Enum, auto
from typing import Generator, List, Optional, Tuple
from PySide6.QtCore import QObject, QTimer, Signal

from sortlab.core.algorithms.base import BaseSortAlgorithm
from sortlab.core.events import EventType, SortEvent, ArraySnapshot
from sortlab.utils.constants import SortOrder, DEFAULT_ANIMATION_DELAY_MS
from sortlab.utils.logger import get_logger

logger = get_logger("AnimationController")


class PlaybackState(Enum):
    STOPPED = auto()
    PLAYING = auto()
    PAUSED = auto()
    FINISHED = auto()


# Preset speed multipliers and their corresponding QTimer intervals (ms)
SPEED_PRESETS = {
    "0.25x": 160,
    "0.5x": 80,
    "1x": 40,
    "2x": 20,
    "4x": 6,
}


class AnimationController(QObject):
    """
    Decoupled playback engine.
    Drives 60fps or variable-speed visual animation while preserving a complete history
    ring-buffer so users can step backward at any moment without corrupting state.
    """
    step_updated = Signal(object)          # Emits ArraySnapshot
    playback_state_changed = Signal(object) # Emits PlaybackState
    progress_changed = Signal(int, int)    # Emits (current_step, total_history_steps)
    playback_finished = Signal()

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_timer_tick)

        self._state = PlaybackState.STOPPED
        self._speed_multiplier = "1x"
        self._timer_interval_ms = SPEED_PRESETS["1x"]

        self._algorithm: Optional[BaseSortAlgorithm] = None
        self._order: SortOrder = SortOrder.ASCENDING
        self._generator: Optional[Generator[SortEvent, None, None]] = None

        self._snapshots: List[ArraySnapshot] = []
        self._current_step_idx: int = 0
        self._is_generator_exhausted: bool = False

    @property
    def state(self) -> PlaybackState:
        return self._state

    @property
    def current_step(self) -> int:
        return self._current_step_idx

    @property
    def total_steps(self) -> int:
        return len(self._snapshots)

    @property
    def current_snapshot(self) -> Optional[ArraySnapshot]:
        if 0 <= self._current_step_idx < len(self._snapshots):
            return self._snapshots[self._current_step_idx]
        return None

    def load_algorithm(
        self,
        algorithm: BaseSortAlgorithm,
        initial_data: List[int],
        order: SortOrder = SortOrder.ASCENDING
    ) -> None:
        """Initializes a new algorithm session with input dataset."""
        self.stop()

        self._algorithm = algorithm
        self._order = order
        self._generator = algorithm.sort_generator(initial_data, order)
        self._is_generator_exhausted = False

        # Create initial baseline snapshot (step 0)
        baseline = ArraySnapshot(
            step_number=0,
            data=list(initial_data),
            highlight_states={},
            sorted_indices=set(),
            description=f"Loaded {algorithm.name} with {len(initial_data)} elements ({order.value}).",
            comparisons=0,
            swaps=0,
            writes=0
        )

        self._snapshots = [baseline]
        self._current_step_idx = 0
        self._set_state(PlaybackState.STOPPED)

        self._emit_update()
        logger.info(f"Loaded algorithm {algorithm.name} into AnimationController.")

    def play(self) -> None:
        """Starts or resumes animation playback."""
        if self._state == PlaybackState.PLAYING:
            return

        if self._state == PlaybackState.FINISHED:
            # If already at the end, restart from beginning
            self.reset()

        self._set_state(PlaybackState.PLAYING)
        self._timer.start(self._timer_interval_ms)
        logger.debug("Playback started.")

    def pause(self) -> None:
        """Pauses animation playback."""
        if self._state == PlaybackState.PLAYING:
            self._timer.stop()
            self._set_state(PlaybackState.PAUSED)
            logger.debug("Playback paused.")

    def resume(self) -> None:
        """Resumes animation playback from paused state."""
        if self._state == PlaybackState.PAUSED:
            self.play()

    def stop(self) -> None:
        """Stops animation timer."""
        self._timer.stop()
        if self._state != PlaybackState.STOPPED:
            self._set_state(PlaybackState.STOPPED)

    def reset(self) -> None:
        """Rewinds playback to step 0 and resets generator."""
        self.stop()
        if not self._snapshots:
            return

        first_snapshot = self._snapshots[0]
        initial_data = list(first_snapshot.data)

        if self._algorithm:
            self._generator = self._algorithm.sort_generator(initial_data, self._order)
            self._is_generator_exhausted = False

        self._snapshots = [first_snapshot.clone()]
        self._current_step_idx = 0
        self._set_state(PlaybackState.STOPPED)

        self._emit_update()
        logger.info("Playback reset to step 0.")

    def step_forward(self) -> bool:
        """Advances animation by one atomic step."""
        # Case 1: Stepping forward within existing history buffer
        if self._current_step_idx < len(self._snapshots) - 1:
            self._current_step_idx += 1
            self._emit_update()
            return True

        # Case 2: At the frontier; consume next event from algorithm generator
        if self._generator is not None and not self._is_generator_exhausted:
            try:
                event = next(self._generator)
                prev_snap = self._snapshots[-1]
                next_snap = self._apply_event_to_snapshot(prev_snap, event)

                self._snapshots.append(next_snap)
                self._current_step_idx = len(self._snapshots) - 1
                self._emit_update()

                if event.event_type == EventType.COMPLETE:
                    self._is_generator_exhausted = True
                    self._finish_playback()

                return True
            except StopIteration:
                self._is_generator_exhausted = True
                self._finish_playback()
                return False

        # Already at the end
        if self._state == PlaybackState.PLAYING:
            self._finish_playback()
        return False

    def step_backward(self) -> bool:
        """Steps back to previous state using the history ring buffer."""
        if self._state == PlaybackState.PLAYING:
            self.pause()

        if self._current_step_idx > 0:
            self._current_step_idx -= 1
            self._emit_update()
            if self._state == PlaybackState.FINISHED:
                self._set_state(PlaybackState.PAUSED)
            return True
        return False

    def set_speed_preset(self, preset_name: str) -> None:
        """Sets animation playback speed ('0.25x', '0.5x', '1x', '2x', '4x')."""
        if preset_name in SPEED_PRESETS:
            self._speed_multiplier = preset_name
            self._timer_interval_ms = SPEED_PRESETS[preset_name]
            if self._timer.isActive():
                self._timer.setInterval(self._timer_interval_ms)
            logger.info(f"Animation speed set to {preset_name} ({self._timer_interval_ms} ms).")

    # --- Internal Handlers ---

    def _on_timer_tick(self) -> None:
        """Called by QTimer to progress animation."""
        if not self.step_forward():
            self._timer.stop()

    def _finish_playback(self) -> None:
        self._timer.stop()
        self._set_state(PlaybackState.FINISHED)
        self.playback_finished.emit()
        logger.info("Animation finished completely.")

    def _set_state(self, new_state: PlaybackState) -> None:
        if self._state != new_state:
            self._state = new_state
            self.playback_state_changed.emit(new_state)

    def _emit_update(self) -> None:
        if 0 <= self._current_step_idx < len(self._snapshots):
            snap = self._snapshots[self._current_step_idx]
            self.step_updated.emit(snap)
            self.progress_changed.emit(self._current_step_idx, len(self._snapshots) - 1)

    def _apply_event_to_snapshot(self, prev: ArraySnapshot, event: SortEvent) -> ArraySnapshot:
        """
        Calculates the next array state from the previous snapshot and incoming SortEvent.
        Applies required color codes:
        - Red: Comparing
        - Yellow/Orange: Swapping / Overwriting
        - Purple: Pivot
        - Green: Sorted
        - Blue: Default (cleared)
        """
        next_data = list(prev.data)
        next_highlights = {}
        next_sorted = set(prev.sorted_indices)
        comparisons = prev.comparisons
        swaps = prev.swaps
        writes = prev.writes
        description = event.description or prev.description

        if event.event_type == EventType.COMPARE:
            # Highlight currently compared elements in RED
            for idx in event.indices:
                if 0 <= idx < len(next_data):
                    next_highlights[idx] = "comparing"
            comparisons += 1

        elif event.event_type == EventType.SWAP:
            # Highlight swapping elements in YELLOW/ORANGE
            if len(event.indices) >= 2:
                i, j = event.indices[0], event.indices[1]
                if 0 <= i < len(next_data) and 0 <= j < len(next_data):
                    next_data[i], next_data[j] = next_data[j], next_data[i]
                    next_highlights[i] = "swapping"
                    next_highlights[j] = "swapping"
                    swaps += 1
                    writes += 2

        elif event.event_type == EventType.OVERWRITE:
            # Highlight mutated elements in YELLOW/ORANGE
            if event.indices and event.values:
                idx = event.indices[0]
                val = event.values[0]
                if 0 <= idx < len(next_data):
                    next_data[idx] = val
                    next_highlights[idx] = "swapping"
                    writes += 1

        elif event.event_type == EventType.PIVOT_SELECT:
            # Highlight pivot elements in PURPLE
            if event.indices:
                idx = event.indices[0]
                if 0 <= idx < len(next_data):
                    next_highlights[idx] = "pivot"

        elif event.event_type == EventType.SUBARRAY_BOUNDS:
            # Range highlight for partition / merge windows
            if len(event.indices) >= 2:
                low, high = event.indices[0], event.indices[1]
                for k in range(max(0, low), min(len(next_data), high + 1)):
                    next_highlights[k] = "subarray"

        elif event.event_type == EventType.AUX_WRITE:
            writes += 1

        elif event.event_type == EventType.MARK_SORTED:
            # Highlight sorted elements in GREEN
            for idx in event.indices:
                if 0 <= idx < len(next_data):
                    next_sorted.add(idx)

        elif event.event_type == EventType.COMPLETE:
            # Entire array is finalized
            next_sorted = set(range(len(next_data)))
            next_highlights = {}
            description = "Algorithm completed. All elements sorted."

        return ArraySnapshot(
            step_number=prev.step_number + 1,
            data=next_data,
            highlight_states=next_highlights,
            sorted_indices=next_sorted,
            description=description,
            comparisons=comparisons,
            swaps=swaps,
            writes=writes,
            line_number=event.line_number
        )

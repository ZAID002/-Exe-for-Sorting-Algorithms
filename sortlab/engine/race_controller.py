"""
Sorting Race Controller for SortLab.
Coordinates 2 to 4 competitive algorithm racing lanes on identical dataset clones,
synchronizing micro-step execution, measuring real-time finish times, and awarding rankings.
"""
import time
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Dict, List, Optional
from PySide6.QtCore import QObject, QTimer, Signal

from sortlab.core.algorithms.base import BaseSortAlgorithm
from sortlab.core.events import EventType, SortEvent, ArraySnapshot
from sortlab.ui.widgets.visualizer_canvas import VisualizerCanvas
from sortlab.utils.constants import SortOrder
from sortlab.utils.logger import get_logger

logger = get_logger("RaceController")


class RaceState(Enum):
    READY = auto()
    RUNNING = auto()
    PAUSED = auto()
    FINISHED = auto()


@dataclass
class RaceLane:
    """Encapsulates execution state for a single racing lane."""
    lane_id: int
    algorithm: BaseSortAlgorithm
    canvas: VisualizerCanvas
    initial_data: List[int]
    current_data: List[int] = field(default_factory=list)
    generator: Optional[any] = None
    is_finished: bool = False
    finish_time_ms: float = 0.0
    rank: Optional[int] = None
    comparisons: int = 0
    swaps: int = 0
    writes: int = 0
    steps: int = 0
    progress_pct: float = 0.0


class RaceController(QObject):
    """
    Synchronized multi-lane race coordinator.
    Steps all active algorithms in lockstep with equal timer cycles,
    providing fair visual races and live rank calculations.
    """
    lane_updated = Signal(int, object)     # (lane_id, RaceLane)
    lane_finished = Signal(int, object)    # (lane_id, RaceLane)
    race_completed = Signal(list)          # (ranked_lanes: List[RaceLane])
    state_changed = Signal(object)         # (RaceState)

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)

        self._state = RaceState.READY
        self._order = SortOrder.ASCENDING
        self._lanes: List[RaceLane] = []
        self._next_rank: int = 1
        self._start_time_ns: int = 0
        self._timer_interval_ms: int = 30  # Default race pace

    @property
    def state(self) -> RaceState:
        return self._state

    @property
    def lanes(self) -> List[RaceLane]:
        return list(self._lanes)

    def setup_race(
        self,
        algorithms: List[BaseSortAlgorithm],
        canvases: List[VisualizerCanvas],
        base_dataset: List[int],
        order: SortOrder = SortOrder.ASCENDING
    ) -> None:
        """Configures 2 to 4 algorithm racing lanes on identical dataset clones."""
        self.reset()
        self._order = order
        self._lanes.clear()
        self._next_rank = 1

        count = min(len(algorithms), len(canvases), 4)
        for i in range(count):
            algo = algorithms[i]
            canvas = canvases[i]
            data_clone = list(base_dataset)

            lane = RaceLane(
                lane_id=i,
                algorithm=algo,
                canvas=canvas,
                initial_data=data_clone,
                current_data=list(data_clone),
                generator=algo.sort_generator(data_clone, order=order)
            )
            canvas.set_data(data_clone)
            self._lanes.append(lane)

        self._set_state(RaceState.READY)
        logger.info(f"Configured race with {len(self._lanes)} lanes on {len(base_dataset)} items.")

    def start(self) -> None:
        """Starts or resumes the grand prix race."""
        if self._state == RaceState.RUNNING:
            return

        if self._state == RaceState.FINISHED:
            self.reset()

        if self._state == RaceState.READY:
            self._start_time_ns = time.perf_counter_ns()
            self._next_rank = 1

        self._set_state(RaceState.RUNNING)
        self._timer.start(self._timer_interval_ms)
        logger.info("Race started.")

    def pause(self) -> None:
        """Pauses the race in place."""
        if self._state == RaceState.RUNNING:
            self._timer.stop()
            self._set_state(RaceState.PAUSED)
            logger.info("Race paused.")

    def resume(self) -> None:
        """Resumes a paused race."""
        if self._state == RaceState.PAUSED:
            self.start()

    def reset(self) -> None:
        """Resets all lanes back to their initial un-sorted dataset."""
        self._timer.stop()
        self._next_rank = 1

        for lane in self._lanes:
            lane.current_data = list(lane.initial_data)
            lane.generator = lane.algorithm.sort_generator(lane.initial_data, order=self._order)
            lane.is_finished = False
            lane.finish_time_ms = 0.0
            lane.rank = None
            lane.comparisons = 0
            lane.swaps = 0
            lane.writes = 0
            lane.steps = 0
            lane.progress_pct = 0.0
            lane.canvas.set_data(lane.initial_data)
            self.lane_updated.emit(lane.lane_id, lane)

        self._set_state(RaceState.READY)
        logger.info("Race reset to initial starting line.")

    def set_speed_interval(self, interval_ms: int) -> None:
        """Controls race timer tick frequency (1ms to 100ms)."""
        self._timer_interval_ms = max(2, interval_ms)
        if self._timer.isActive():
            self._timer.setInterval(self._timer_interval_ms)

    def _on_tick(self) -> None:
        """Advances each active lane by one atomic step per tick."""
        all_finished = True

        for lane in self._lanes:
            if lane.is_finished:
                continue

            all_finished = False
            lane.steps += 1

            try:
                event: SortEvent = next(lane.generator)
                self._apply_event_to_lane(lane, event)

                if event.event_type == EventType.COMPLETE:
                    self._mark_lane_finished(lane)

            except StopIteration:
                self._mark_lane_finished(lane)

            self.lane_updated.emit(lane.lane_id, lane)

        if all_finished:
            self._timer.stop()
            self._set_state(RaceState.FINISHED)
            ranked = sorted(self._lanes, key=lambda l: (l.rank if l.rank else 999, l.finish_time_ms))
            self.race_completed.emit(ranked)
            logger.info("Race fully completed.")

    def _apply_event_to_lane(self, lane: RaceLane, event: SortEvent) -> None:
        """Updates lane statistics and paints event onto its canvas."""
        highlights = {}
        sorted_indices = set()

        if event.event_type == EventType.COMPARE:
            lane.comparisons += 1
            for idx in event.indices:
                highlights[idx] = "comparing"

        elif event.event_type == EventType.SWAP:
            lane.swaps += 1
            lane.writes += 2
            if len(event.indices) >= 2:
                i, j = event.indices[0], event.indices[1]
                lane.current_data[i], lane.current_data[j] = lane.current_data[j], lane.current_data[i]
                highlights[i] = "swapping"
                highlights[j] = "swapping"

        elif event.event_type == EventType.OVERWRITE:
            lane.writes += 1
            if event.indices and event.values:
                i = event.indices[0]
                lane.current_data[i] = event.values[0]
                highlights[i] = "swapping"

        elif event.event_type == EventType.PIVOT_SELECT:
            if event.indices:
                highlights[event.indices[0]] = "pivot"

        elif event.event_type == EventType.MARK_SORTED:
            for idx in event.indices:
                sorted_indices.add(idx)

        elif event.event_type == EventType.COMPLETE:
            sorted_indices = set(range(len(lane.current_data)))

        snap = ArraySnapshot(
            step_number=lane.steps,
            data=lane.current_data,
            highlight_states=highlights,
            sorted_indices=sorted_indices,
            description=event.description or f"{lane.algorithm.name} running..."
        )
        lane.canvas.render_snapshot(snap)

    def _mark_lane_finished(self, lane: RaceLane) -> None:
        """Marks a lane finished, stamps elapsed wall-clock time, and awards podium rank."""
        if lane.is_finished:
            return

        lane.is_finished = True
        elapsed_ns = time.perf_counter_ns() - self._start_time_ns
        lane.finish_time_ms = round(elapsed_ns / 1e6, 2)
        lane.rank = self._next_rank
        self._next_rank += 1

        # Render complete sorted canvas
        snap = ArraySnapshot(
            step_number=lane.steps,
            data=lane.current_data,
            highlight_states={},
            sorted_indices=set(range(len(lane.current_data))),
            description=f"Finished! Rank: #{lane.rank} in {lane.finish_time_ms} ms."
        )
        lane.canvas.render_snapshot(snap)
        self.lane_finished.emit(lane.lane_id, lane)
        logger.info(f"Lane #{lane.lane_id + 1} ({lane.algorithm.name}) finished at Rank #{lane.rank} ({lane.finish_time_ms} ms).")

    def _set_state(self, state: RaceState) -> None:
        if self._state != state:
            self._state = state
            self.state_changed.emit(state)

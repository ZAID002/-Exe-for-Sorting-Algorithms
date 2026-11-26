"""
Sorting Race View for SortLab.
Coordinates 2 to 4 concurrent algorithm racing lanes running side-by-side on identical dataset copies,
synchronized in micro-steps with real-time rank computation and a victory podium.
"""
from typing import Optional, List, Dict
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QComboBox,
    QProgressBar,
    QSlider,
)

from sortlab.ui.views.base_view import BaseView
from sortlab.ui.widgets.visualizer_canvas import VisualizerCanvas
from sortlab.engine.race_controller import RaceController, RaceState, RaceLane
from sortlab.core.registry import AlgorithmRegistry
from sortlab.services.dataset_service import DatasetService
from sortlab.utils.constants import SortOrder


class RaceLaneWidget(QFrame):
    """Visual container for a single racing lane."""

    def __init__(self, lane_id: int, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setProperty("class", "card")
        self.lane_id = lane_id

        self._init_ui()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        # Header: Lane title, Algo combo, Status badge
        h_top = QHBoxLayout()
        self.lbl_lane = QLabel(f"LANE {self.lane_id + 1}:")
        self.lbl_lane.setProperty("class", "stat-label")
        h_top.addWidget(self.lbl_lane)

        self.cmb_algo = QComboBox()
        for algo in AlgorithmRegistry.get_all():
            self.cmb_algo.addItem(algo.name, algo.id)
        h_top.addWidget(self.cmb_algo)

        h_top.addStretch()

        self.lbl_status = QLabel("Ready")
        self.lbl_status.setProperty("class", "badge")
        h_top.addWidget(self.lbl_status)

        layout.addLayout(h_top)

        # Dedicated QPainter canvas for this lane
        self.canvas = VisualizerCanvas(self)
        self.canvas.setMinimumHeight(170)
        layout.addWidget(self.canvas)

        # Live Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(12)
        layout.addWidget(self.progress_bar)

        # Live stats row
        h_stats = QHBoxLayout()
        self.lbl_comp = QLabel("Comp: 0")
        self.lbl_swaps = QLabel("Swaps: 0")
        self.lbl_time = QLabel("Time: 0.00 ms")

        for lbl in (self.lbl_comp, self.lbl_swaps, self.lbl_time):
            lbl.setStyleSheet("font-size: 11px; color: #94a3b8; font-weight: 500;")
            h_stats.addWidget(lbl)

        h_stats.addStretch()
        layout.addLayout(h_stats)

    def update_lane(self, lane: RaceLane) -> None:
        """Updates stats, progress bar, and badge."""
        self.lbl_comp.setText(f"Comp: {lane.comparisons:,}")
        self.lbl_swaps.setText(f"Swaps: {lane.swaps:,}")

        if lane.is_finished:
            self.progress_bar.setValue(100)
            self.lbl_time.setText(f"Time: {lane.finish_time_ms} ms")

            medals = {1: "🥇 1st Place", 2: "🥈 2nd Place", 3: "🥉 3rd Place", 4: "4th Place"}
            medal_text = medals.get(lane.rank, f"#{lane.rank}")

            self.lbl_status.setText(f"{medal_text} ({lane.finish_time_ms} ms)")
            if lane.rank == 1:
                self.lbl_status.setStyleSheet("background: #f59e0b22; color: #f59e0b; border: 1px solid #f59e0b; font-weight: 700;")
            else:
                self.lbl_status.setStyleSheet("background: #10b98122; color: #10b981; border: 1px solid #10b981; font-weight: 600;")
        else:
            self.lbl_status.setText(f"Step #{lane.steps}")
            self.lbl_status.setStyleSheet("")


class RaceView(BaseView):
    """
    Multi-algorithm live competitive sorting race.
    Pits 2 to 4 algorithms against each other on identical dataset copies simultaneously.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Sorting Race (Grand Prix)",
            subtitle="Multi-lane competition determining the fastest algorithm on the current dataset.",
            action_text="Start Grand Prix 🏁",
            parent=parent
        )

        self._controller = RaceController(self)
        self.header.action_clicked.connect(self._on_start_clicked)

        self._lane_widgets: List[RaceLaneWidget] = []
        self._init_ui()
        self._wire_signals()

        # Initial setup with 4 default competitors
        self._setup_lanes()

    def _init_ui(self) -> None:
        # 1. Race Control Toolbar Card
        ctrl_card = QFrame()
        ctrl_card.setProperty("class", "card")

        c_layout = QHBoxLayout(ctrl_card)
        c_layout.setContentsMargins(16, 10, 16, 10)
        c_layout.setSpacing(14)

        # Number of lanes
        b_lanes = QVBoxLayout()
        b_lanes.setSpacing(2)
        lbl_l = QLabel("ACTIVE RACERS:")
        lbl_l.setProperty("class", "stat-label")
        self.cmb_lane_count = QComboBox()
        self.cmb_lane_count.addItem("2 Competitors", 2)
        self.cmb_lane_count.addItem("3 Competitors", 3)
        self.cmb_lane_count.addItem("4 Competitors", 4)
        self.cmb_lane_count.setCurrentIndex(2)  # Default 4 competitors
        self.cmb_lane_count.currentIndexChanged.connect(self._setup_lanes)
        b_lanes.addWidget(lbl_l)
        b_lanes.addWidget(self.cmb_lane_count)
        c_layout.addLayout(b_lanes)

        # Speed slider
        b_speed = QVBoxLayout()
        b_speed.setSpacing(2)
        lbl_s = QLabel("RACE SPEED:")
        lbl_s.setProperty("class", "stat-label")
        self.slider_speed = QSlider(Qt.Orientation.Horizontal)
        self.slider_speed.setRange(2, 60)
        self.slider_speed.setValue(25)
        self.slider_speed.valueChanged.connect(self._controller.set_speed_interval)
        b_speed.addWidget(lbl_s)
        b_speed.addWidget(self.slider_speed)
        c_layout.addLayout(b_speed)

        c_layout.addStretch()

        # Action Buttons
        self.btn_start = QPushButton("🏁  Start Grand Prix")
        self.btn_start.setProperty("class", "btn-primary")
        self.btn_start.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_start.clicked.connect(self._on_start_clicked)
        c_layout.addWidget(self.btn_start)

        self.btn_pause = QPushButton("⏸️  Pause")
        self.btn_pause.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pause.clicked.connect(self._controller.pause)
        c_layout.addWidget(self.btn_pause)

        self.btn_reset = QPushButton("🔄  Reset Starting Line")
        self.btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_reset.clicked.connect(self._controller.reset)
        c_layout.addWidget(self.btn_reset)

        self.content_layout.addWidget(ctrl_card)

        # 2. Victory Podium Banner
        self.podium_card = QFrame()
        self.podium_card.setProperty("class", "card")
        self.podium_card.setStyleSheet(
            "background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e293b, stop:1 #0f172a); "
            "border: 1px solid #f59e0b; border-radius: 10px; padding: 12px 16px;"
        )

        p_layout = QHBoxLayout(self.podium_card)
        p_layout.setContentsMargins(12, 8, 12, 8)

        lbl_cup = QLabel("🏁")
        lbl_cup.setStyleSheet("font-size: 32px;")
        p_layout.addWidget(lbl_cup)

        v_pod = QVBoxLayout()
        v_pod.setSpacing(2)
        self.lbl_podium_title = QLabel("Grand Prix Starting Grid Ready")
        self.lbl_podium_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #f8fafc;")
        self.lbl_podium_standings = QLabel("Press 'Start Grand Prix' to begin simultaneous real-time sorting race.")
        self.lbl_podium_standings.setStyleSheet("font-size: 12px; color: #94a3b8;")
        v_pod.addWidget(self.lbl_podium_title)
        v_pod.addWidget(self.lbl_podium_standings)
        p_layout.addLayout(v_pod)
        p_layout.addStretch()

        self.content_layout.addWidget(self.podium_card)

        # 3. 2x2 Racing Lanes Grid
        self.lanes_container = QFrame()
        self.lanes_grid = QGridLayout(self.lanes_container)
        self.lanes_grid.setContentsMargins(0, 0, 0, 0)
        self.lanes_grid.setSpacing(14)

        # Create 4 lane cards
        defaults = ["Quick Sort", "Merge Sort", "Heap Sort", "Insertion Sort"]
        for i in range(4):
            lane_w = RaceLaneWidget(lane_id=i, parent=self)
            lane_w.cmb_algo.setCurrentText(defaults[i])
            lane_w.cmb_algo.currentIndexChanged.connect(self._setup_lanes)
            self._lane_widgets.append(lane_w)

        self.content_layout.addWidget(self.lanes_container)

    def _wire_signals(self) -> None:
        self._controller.lane_updated.connect(self._on_lane_updated)
        self._controller.race_completed.connect(self._on_race_completed)
        self._controller.state_changed.connect(self._on_state_changed)

    def _setup_lanes(self) -> None:
        """Configures active lanes in grid and primes RaceController."""
        count = self.cmb_lane_count.currentData() or 4
        dataset = DatasetService.instance().current_data

        # Reposition active lane cards in grid
        for i, lane_w in enumerate(self._lane_widgets):
            self.lanes_grid.removeWidget(lane_w)
            if i < count:
                lane_w.setVisible(True)
                row = i // 2
                col = i % 2
                self.lanes_grid.addWidget(lane_w, row, col)
            else:
                lane_w.setVisible(False)

        # Collect algorithms
        algos = []
        canvases = []
        for i in range(count):
            algo_id = self._lane_widgets[i].cmb_algo.currentData()
            algos.append(AlgorithmRegistry.get(algo_id))
            canvases.append(self._lane_widgets[i].canvas)

        self._controller.setup_race(algos, canvases, dataset, order=SortOrder.ASCENDING)
        self.lbl_podium_title.setText(f"Starting Grid: {count} Competitors Ready")
        self.lbl_podium_standings.setText(f"Racers queued on identical {len(dataset)}-item dataset clone.")

    def _on_start_clicked(self) -> None:
        if self._controller.state == RaceState.RUNNING:
            self._controller.pause()
        else:
            self._controller.start()

    def _on_state_changed(self, state: RaceState) -> None:
        if state == RaceState.RUNNING:
            self.btn_start.setText("⏸️  Pause Race")
            self.btn_start.setProperty("class", "btn-accent")
        elif state == RaceState.PAUSED:
            self.btn_start.setText("▶️  Resume Race")
            self.btn_start.setProperty("class", "btn-primary")
        elif state == RaceState.FINISHED:
            self.btn_start.setText("🔄  Replay Grand Prix")
            self.btn_start.setProperty("class", "btn-primary")
        else:
            self.btn_start.setText("🏁  Start Grand Prix")
            self.btn_start.setProperty("class", "btn-primary")

        self.btn_start.style().unpolish(self.btn_start)
        self.btn_start.style().polish(self.btn_start)

    def _on_lane_updated(self, lane_id: int, lane: RaceLane) -> None:
        if lane_id < len(self._lane_widgets):
            self._lane_widgets[lane_id].update_lane(lane)

    def _on_race_completed(self, ranked_lanes: List[RaceLane]) -> None:
        if not ranked_lanes:
            return

        winner = ranked_lanes[0]
        self.lbl_podium_title.setText(f"🥇 Winner: {winner.algorithm.name} ({winner.finish_time_ms} ms)")

        standings = []
        medals = {1: "🥇", 2: "🥈", 3: "🥉", 4: "4th"}
        for l in ranked_lanes:
            standings.append(f"{medals.get(l.rank, '')} {l.algorithm.name} ({l.finish_time_ms} ms)")

        self.lbl_podium_standings.setText(" • ".join(standings))

"""
Playback Controls Bar for SortLab.
Provides buttons for Play, Pause, Resume, Next Step, Previous Step, Reset,
and Speed selection presets (0.25x, 0.5x, 1x, 2x, 4x).
"""
from typing import Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QProgressBar,
    QWidget,
)

from sortlab.engine.animation_controller import AnimationController, PlaybackState


class PlaybackBar(QFrame):
    """
    Dedicated playback toolbar controlling the AnimationController.
    """

    def __init__(
        self,
        controller: AnimationController,
        parent: Optional[QWidget] = None
    ) -> None:
        super().__init__(parent)
        self.setProperty("class", "card")

        self._controller = controller
        self._controller.playback_state_changed.connect(self._on_state_changed)
        self._controller.progress_changed.connect(self._on_progress_changed)

        self._init_ui()

    def _init_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(10)

        # 1. Step Backward (Previous Step)
        self.btn_prev = QPushButton("⏮️  Previous Step")
        self.btn_prev.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_prev.setToolTip("Step backward by one algorithmic operation")
        self.btn_prev.clicked.connect(self._controller.step_backward)
        layout.addWidget(self.btn_prev)

        # 2. Play / Pause Toggle
        self.btn_play_pause = QPushButton("▶️  Play")
        self.btn_play_pause.setProperty("class", "btn-primary")
        self.btn_play_pause.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_play_pause.clicked.connect(self._on_play_pause_clicked)
        layout.addWidget(self.btn_play_pause)

        # 3. Step Forward (Next Step)
        self.btn_next = QPushButton("⏭️  Next Step")
        self.btn_next.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_next.setToolTip("Advance by one atomic comparison, swap, or write")
        self.btn_next.clicked.connect(self._controller.step_forward)
        layout.addWidget(self.btn_next)

        # 4. Reset
        self.btn_reset = QPushButton("🔄  Reset")
        self.btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_reset.setToolTip("Rewind execution to initial array state")
        self.btn_reset.clicked.connect(self._controller.reset)
        layout.addWidget(self.btn_reset)

        # Divider
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("color: #334155; margin: 4px 8px;")
        layout.addWidget(sep)

        # 5. Speed Selector Presets (0.25x, 0.5x, 1x, 2x, 4x)
        lbl_speed = QLabel("SPEED:")
        lbl_speed.setProperty("class", "stat-label")
        layout.addWidget(lbl_speed)

        self.cmb_speed = QComboBox()
        self.cmb_speed.addItems(["0.25x", "0.5x", "1x", "2x", "4x"])
        self.cmb_speed.setCurrentText("1x")
        self.cmb_speed.currentTextChanged.connect(self._controller.set_speed_preset)
        self.cmb_speed.setFixedWidth(85)
        layout.addWidget(self.cmb_speed)

        layout.addStretch()

        # 6. Step Count Label
        self.lbl_step = QLabel("Step: 0")
        self.lbl_step.setStyleSheet("font-size: 12px; font-weight: 600; color: #38bdf8;")
        layout.addWidget(self.lbl_step)

    def _on_play_pause_clicked(self) -> None:
        if self._controller.state == PlaybackState.PLAYING:
            self._controller.pause()
        else:
            self._controller.play()

    def _on_state_changed(self, state: PlaybackState) -> None:
        if state == PlaybackState.PLAYING:
            self.btn_play_pause.setText("⏸️  Pause")
            self.btn_play_pause.setProperty("class", "btn-accent")
        elif state == PlaybackState.PAUSED:
            self.btn_play_pause.setText("▶️  Resume")
            self.btn_play_pause.setProperty("class", "btn-primary")
        elif state == PlaybackState.FINISHED:
            self.btn_play_pause.setText("🔄  Replay")
            self.btn_play_pause.setProperty("class", "btn-primary")
        else:
            self.btn_play_pause.setText("▶️  Play")
            self.btn_play_pause.setProperty("class", "btn-primary")

        self.btn_play_pause.style().unpolish(self.btn_play_pause)
        self.btn_play_pause.style().polish(self.btn_play_pause)

    def _on_progress_changed(self, current: int, total: int) -> None:
        self.lbl_step.setText(f"Step: {current} / {max(current, total)}")

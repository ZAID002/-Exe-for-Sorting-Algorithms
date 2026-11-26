"""
Visualization view for SortLab.
Allows switching visual styles (Vertical Bars, Scatter Plot, Color Gradients, Bucket Grid).
"""
from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QRadioButton,
    QButtonGroup,
)

from sortlab.ui.views.base_view import BaseView


class VisualizationView(BaseView):
    """View allowing selection of custom QPainter rendering modes."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Sorting Visualization Modes",
            subtitle="Explore different mathematical representations and visual representations.",
            action_text="Canvas Preview 👁️",
            parent=parent
        )
        self._build_ui()

    def _build_ui(self) -> None:
        # Style Selector Card
        style_card = QFrame()
        style_card.setProperty("class", "card")

        layout = QVBoxLayout(style_card)
        lbl_head = QLabel("AVAILABLE VISUALIZATION PARADIGMS")
        lbl_head.setProperty("class", "section-title")
        layout.addWidget(lbl_head)

        grid = QGridLayout()
        grid.setSpacing(12)

        modes = [
            ("Classic Bar Chart", "Standard vertical bars height-proportional to value. Best for comparison sorts.", "📊"),
            ("Scatter Plot", "Points plotted on an (x, y) Cartesian plane showing clustering and dispersion.", "⛬"),
            ("Color Gradient Map", "Horizontal spectrum with hues corresponding to magnitudes.", "🌈"),
            ("Dual Array / Buckets", "Primary array alongside auxiliary buckets for Counting & Radix Sort.", "🗂️"),
        ]

        self.btn_group = QButtonGroup(self)

        for i, (name, desc, icon) in enumerate(modes):
            row = i // 2
            col = i % 2

            box = QFrame()
            box.setProperty("class", "stat-box")
            b_layout = QVBoxLayout(box)
            b_layout.setSpacing(4)

            rb = QRadioButton(f"{icon}  {name}")
            rb.setStyleSheet("font-weight: 700; font-size: 14px;")
            if i == 0:
                rb.setChecked(True)
            self.btn_group.addButton(rb, i)
            b_layout.addWidget(rb)

            lbl_d = QLabel(desc)
            lbl_d.setWordWrap(True)
            lbl_d.setStyleSheet("font-size: 12px; color: #94a3b8;")
            b_layout.addWidget(lbl_d)

            grid.addWidget(box, row, col)

        layout.addLayout(grid)
        self.content_layout.addWidget(style_card)

        # Color State Legend Card
        legend_card = QFrame()
        legend_card.setProperty("class", "card")

        l_layout = QVBoxLayout(legend_card)
        lbl_leg = QLabel("VISUAL STATE COLOR CODES")
        lbl_leg.setProperty("class", "section-title")
        l_layout.addWidget(lbl_leg)

        h_states = QHBoxLayout()
        h_states.setSpacing(12)

        states = [
            ("Normal Elements", "#3b82f6"),
            ("Currently Compared", "#ef4444"),
            ("Swapping / Overwriting", "#f59e0b"),
            ("Pivot Elements", "#a855f7"),
            ("Sorted Elements", "#10b981"),
        ]

        for name, color in states:
            chip = QFrame()
            chip.setStyleSheet(
                f"background-color: {color}22; border: 1px solid {color}; "
                f"border-radius: 8px; padding: 8px 14px;"
            )
            c_layout = QHBoxLayout(chip)
            c_layout.setContentsMargins(4, 4, 4, 4)
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 14px;")
            c_layout.addWidget(dot)
            lbl_n = QLabel(name)
            lbl_n.setStyleSheet("font-size: 12px; font-weight: 600; color: #f8fafc;")
            c_layout.addWidget(lbl_n)
            h_states.addWidget(chip)

        h_states.addStretch()
        l_layout.addLayout(h_states)
        self.content_layout.addWidget(legend_card)

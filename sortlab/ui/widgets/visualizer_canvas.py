"""
Custom QPainter Visualizer Canvas for SortLab.
Renders elements as vertical bars with exact color highlighting,
handles positive and negative value ranges with zero-axis alignment,
and displays numerical value annotations for smaller arrays.
"""
from typing import Dict, List, Optional, Set
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import (
    QPainter,
    QColor,
    QPen,
    QBrush,
    QFont,
    QPaintEvent,
)
from PySide6.QtWidgets import QWidget

from sortlab.core.events import ArraySnapshot


# Strict Color Definitions matching User Requirements
COLOR_BLUE = QColor("#3b82f6")     # Normal / Default elements (Blue)
COLOR_RED = QColor("#ef4444")      # Currently compared elements (Red)
COLOR_YELLOW = QColor("#f59e0b")   # Swapping / Moving elements (Yellow/Orange)
COLOR_PURPLE = QColor("#a855f7")   # Pivot elements (Purple)
COLOR_GREEN = QColor("#10b981")    # Sorted elements (Green)
COLOR_SUBARRAY = QColor("#0284c7") # Active partition window (Sky Blue)

COLOR_BG_DARK = QColor("#0b0f19")   # Canvas background slate
COLOR_GRID = QColor("#1e293b")      # Grid / baseline line color
COLOR_TEXT_LIGHT = QColor("#f8fafc")# Text label color


class VisualizerCanvas(QWidget):
    """
    High-performance custom QPainter rendering widget.
    Paints dynamic bar charts representing the exact operations of sorting algorithms.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(280)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, False)

        self._data: List[int] = []
        self._highlights: Dict[int, str] = {}
        self._sorted_indices: Set[int] = set()
        self._step_description: str = "Ready"

    def render_snapshot(self, snapshot: Optional[ArraySnapshot]) -> None:
        """Updates the canvas display from an ArraySnapshot and schedules a repaint."""
        if snapshot is None:
            self._data = []
            self._highlights = {}
            self._sorted_indices = set()
            self._step_description = "Empty"
        else:
            self._data = list(snapshot.data)
            self._highlights = dict(snapshot.highlight_states)
            self._sorted_indices = set(snapshot.sorted_indices)
            self._step_description = snapshot.description

        self.update()

    def set_data(self, data: List[int]) -> None:
        """Sets initial un-highlighted dataset."""
        self._data = list(data)
        self._highlights = {}
        self._sorted_indices = set()
        self._step_description = f"Dataset with {len(data)} items ready."
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:
        """Executes double-buffered custom drawing with QPainter."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        width = self.width()
        height = self.height()

        # 1. Fill Canvas Background
        painter.fillRect(0, 0, width, height, COLOR_BG_DARK)

        n = len(self._data)
        if n == 0:
            self._draw_empty_state(painter, width, height)
            painter.end()
            return

        # 2. Geometry & Bounds Setup
        margin_x = 24.0
        margin_y = 28.0
        avail_w = max(10.0, width - 2 * margin_x)
        avail_h = max(20.0, height - 2 * margin_y)

        # Spacing logic: for small arrays have a gap, for dense arrays pack tightly
        spacing = 4.0 if n <= 40 else (2.0 if n <= 100 else 1.0)
        if n > 250:
            spacing = 0.0

        bar_width = max(1.0, (avail_w - (n - 1) * spacing) / n)

        # Value bounds (handles negative numbers)
        min_val = min(self._data)
        max_val = max(self._data)

        has_negatives = min_val < 0
        has_positives = max_val > 0

        # Calculate Zero Baseline (Y0)
        if has_negatives and has_positives:
            val_span = max(1, max_val - min_val)
            positive_ratio = max_val / val_span
            zero_y = margin_y + (1.0 - positive_ratio) * avail_h
        elif has_negatives and not has_positives:
            zero_y = margin_y
            val_span = max(1, abs(min_val))
        else:
            zero_y = height - margin_y
            val_span = max(1, max_val)

        # 3. Draw Zero Axis Baseline if mixed range
        if has_negatives and has_positives:
            pen_axis = QPen(QColor("#475569"), 1, Qt.PenStyle.DashLine)
            painter.setPen(pen_axis)
            painter.drawLine(int(margin_x), int(zero_y), int(width - margin_x), int(zero_y))

        # 4. Draw Bars
        font = QFont("Consolas", 9, QFont.Weight.Bold)
        painter.setFont(font)

        for i, val in enumerate(self._data):
            x = margin_x + i * (bar_width + spacing)

            # Determine Bar Height
            if has_negatives and has_positives:
                val_span = max(1, max_val - min_val)
                bar_h = (abs(val) / val_span) * avail_h
            else:
                bar_h = (abs(val) / val_span) * avail_h

            bar_h = max(3.0, bar_h)  # minimum height for visibility

            # Bar Rectangle
            if val >= 0:
                y = zero_y - bar_h
                rect = QRectF(x, y, bar_width, bar_h)
            else:
                y = zero_y
                rect = QRectF(x, y, bar_width, bar_h)

            # Select Color strictly matching instructions
            color = self._get_bar_color(i)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(color))

            # Rounded bar top/bottom
            radius = min(4.0, bar_width / 2.0)
            painter.drawRoundedRect(rect, radius, radius)

            # Draw Number Annotations for smaller arrays (N <= 35)
            if n <= 35:
                painter.setPen(QPen(COLOR_TEXT_LIGHT))
                text_str = str(val)
                text_rect = QRectF(x - 10, y - 18 if val >= 0 else y + bar_h + 3, bar_width + 20, 16)
                painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, text_str)

        # 5. Draw status legend / operation description at top
        painter.setPen(QPen(QColor("#94a3b8")))
        desc_font = QFont("Segoe UI", 9)
        painter.setFont(desc_font)
        painter.drawText(int(margin_x), 18, self._step_description)

        painter.end()

    def _get_bar_color(self, index: int) -> QColor:
        """
        Maps element state to required color tokens:
        - RED: currently compared
        - YELLOW/ORANGE: swapping or moving
        - PURPLE: pivot element
        - GREEN: sorted element
        - BLUE: normal element
        """
        if index in self._highlights:
            state = self._highlights[index]
            if state == "comparing":
                return COLOR_RED        # Red
            elif state in ("swapping", "overwriting"):
                return COLOR_YELLOW     # Yellow/Orange
            elif state == "pivot":
                return COLOR_PURPLE     # Purple
            elif state == "subarray":
                return COLOR_SUBARRAY

        if index in self._sorted_indices:
            return COLOR_GREEN          # Green

        return COLOR_BLUE               # Normal Blue

    def _draw_empty_state(self, painter: QPainter, width: int, height: int) -> None:
        painter.setPen(QPen(QColor("#64748b")))
        font = QFont("Segoe UI", 13, QFont.Weight.DemiBold)
        painter.setFont(font)
        text = "No dataset loaded. Generate or enter numbers above."
        painter.drawText(QRectF(0, 0, width, height), Qt.AlignmentFlag.AlignCenter, text)

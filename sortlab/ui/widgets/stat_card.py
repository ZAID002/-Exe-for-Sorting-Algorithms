"""
Reusable metric card widget for SortLab.
"""
from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel


class StatCard(QFrame):
    """
    A sleek, styled card showing a key metric with title, main value,
    icon/indicator, and supporting sub-label.
    """

    def __init__(
        self,
        title: str,
        value: str = "-",
        subtext: str = "",
        icon_text: str = "",
        parent: Optional[QFrame] = None
    ) -> None:
        super().__init__(parent)
        self.setProperty("class", "card")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(6)

        # Top row: title & optional icon
        top_row = QHBoxLayout()
        self._lbl_title = QLabel(title.upper())
        self._lbl_title.setProperty("class", "stat-label")
        top_row.addWidget(self._lbl_title)
        top_row.addStretch()

        if icon_text:
            self._lbl_icon = QLabel(icon_text)
            self._lbl_icon.setStyleSheet("font-size: 16px;")
            top_row.addWidget(self._lbl_icon)

        layout.addLayout(top_row)

        # Main Value
        self._lbl_value = QLabel(value)
        self._lbl_value.setProperty("class", "stat-value")
        layout.addWidget(self._lbl_value)

        # Subtext / Delta / Annotation
        self._lbl_subtext = QLabel(subtext)
        self._lbl_subtext.setProperty("class", "page-subtitle")
        layout.addWidget(self._lbl_subtext)

    def set_value(self, value: str) -> None:
        self._lbl_value.setText(value)

    def set_subtext(self, subtext: str) -> None:
        self._lbl_subtext.setText(subtext)

    def update_value(self, value: str, subtext: Optional[str] = None) -> None:
        self._lbl_value.setText(value)
        if subtext is not None:
            self._lbl_subtext.setText(subtext)

    @property
    def lbl_value(self) -> QLabel:
        return self._lbl_value

    @property
    def lbl_subtext(self) -> QLabel:
        return self._lbl_subtext

    def set_title(self, title: str) -> None:
        self._lbl_title.setText(title.upper())

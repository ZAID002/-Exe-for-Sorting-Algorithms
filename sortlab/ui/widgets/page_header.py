"""
Standard header bar widget for views in SortLab.
"""
from typing import Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel, QPushButton


class PageHeader(QFrame):
    """
    Standard header displaying page title, contextual subtitle,
    and optional action button.
    """
    action_clicked = Signal()

    def __init__(
        self,
        title: str,
        subtitle: str = "",
        action_text: Optional[str] = None,
        parent: Optional[QFrame] = None
    ) -> None:
        super().__init__(parent)
        self.setObjectName("headerBar")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 16)
        layout.setSpacing(12)

        # Title & Subtitle block
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        self._lbl_title = QLabel(title)
        self._lbl_title.setProperty("class", "page-title")
        text_layout.addWidget(self._lbl_title)

        if subtitle:
            self._lbl_subtitle = QLabel(subtitle)
            self._lbl_subtitle.setProperty("class", "page-subtitle")
            text_layout.addWidget(self._lbl_subtitle)
        else:
            self._lbl_subtitle = None

        layout.addLayout(text_layout)
        layout.addStretch()

        # Optional Action Button
        if action_text:
            self._btn_action = QPushButton(action_text)
            self._btn_action.setProperty("class", "btn-primary")
            self._btn_action.clicked.connect(self.action_clicked.emit)
            layout.addWidget(self._btn_action)
        else:
            self._btn_action = None

    def set_title(self, title: str) -> None:
        self._lbl_title.setText(title)

    def set_subtitle(self, subtitle: str) -> None:
        if self._lbl_subtitle:
            self._lbl_subtitle.setText(subtitle)

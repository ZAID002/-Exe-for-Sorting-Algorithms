"""
Base view class for all 12 modules in SortLab.
Provides standard layout, scrolling, and header integration.
"""
from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QScrollArea,
    QFrame,
)

from sortlab.ui.widgets.page_header import PageHeader


class BaseView(QWidget):
    """
    Base scaffold for views.
    Ensures visual consistency, responsive scrolling, and unified header styling.
    """

    def __init__(
        self,
        title: str,
        subtitle: str = "",
        action_text: Optional[str] = None,
        parent: Optional[QWidget] = None
    ) -> None:
        super().__init__(parent)

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Header Bar
        self.header = PageHeader(title=title, subtitle=subtitle, action_text=action_text)
        root_layout.addWidget(self.header)

        # Scroll Area for main content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        content_container = QWidget()
        self.content_layout = QVBoxLayout(content_container)
        self.content_layout.setContentsMargins(24, 16, 24, 24)
        self.content_layout.setSpacing(20)

        scroll.setWidget(content_container)
        root_layout.addWidget(scroll)

    def set_header_title(self, title: str) -> None:
        self.header.set_title(title)

    def set_header_subtitle(self, subtitle: str) -> None:
        self.header.set_subtitle(subtitle)

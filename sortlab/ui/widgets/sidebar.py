"""
Sidebar navigation widget for SortLab.
"""
from typing import Dict, List, Tuple
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QWidget,
)

from sortlab.ui.theme.theme_manager import ThemeManager


NAV_GROUPS: List[Tuple[str, List[Tuple[str, str, str]]]] = [
    (
        "CORE LAB",
        [
            ("dashboard", "Dashboard", "📊"),
            ("playground", "Sorting Playground", "🧪"),
            ("algorithm_select", "Algorithm Selection", "📑"),
            ("visualization", "Visualization Modes", "👁️"),
        ]
    ),
    (
        "ANALYSIS & BENCHMARKS",
        [
            ("comparison", "Algorithm Comparison", "⚖️"),
            ("race", "Sorting Race", "🏁"),
            ("complexity", "Complexity Analyzer", "📈"),
            ("dataset", "Dataset Analyzer", "🎲"),
        ]
    ),
    (
        "LEARNING & REPORTS",
        [
            ("learning", "Learning Center", "🎓"),
            ("reports", "Performance Reports", "📄"),
            ("history", "Experiment History", "🕒"),
        ]
    ),
    (
        "SYSTEM",
        [
            ("settings", "Settings", "⚙️"),
        ]
    )
]


class Sidebar(QFrame):
    """Modern collapsible/clean navigation sidebar with grouped destinations."""
    navigation_requested = Signal(str)

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(250)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 16, 12, 16)
        main_layout.setSpacing(12)

        # Brand / App Title
        brand_box = QVBoxLayout()
        brand_box.setSpacing(2)

        lbl_logo = QLabel("SORTLAB")
        lbl_logo.setStyleSheet(
            "font-size: 19px; font-weight: 800; letter-spacing: 1.5px; color: #3b82f6;"
        )
        brand_box.addWidget(lbl_logo)

        lbl_tagline = QLabel("Algorithm Analysis Suite")
        lbl_tagline.setStyleSheet(
            "font-size: 11px; font-weight: 500; color: #64748b;"
        )
        brand_box.addWidget(lbl_tagline)

        main_layout.addLayout(brand_box)

        # Subtle divider
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: #1e293b;")
        main_layout.addWidget(sep)

        # Scrollable Navigation Item List
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        nav_container = QWidget()
        self._nav_layout = QVBoxLayout(nav_container)
        self._nav_layout.setContentsMargins(0, 4, 0, 4)
        self._nav_layout.setSpacing(4)

        self._nav_buttons: Dict[str, QPushButton] = {}

        for group_title, items in NAV_GROUPS:
            # Group header label
            lbl_group = QLabel(group_title)
            lbl_group.setStyleSheet(
                "font-size: 10px; font-weight: 700; color: #64748b; "
                "letter-spacing: 1px; margin-top: 10px; margin-bottom: 2px;"
            )
            self._nav_layout.addWidget(lbl_group)

            for key, label, icon in items:
                btn = QPushButton(f"{icon}  {label}")
                btn.setProperty("class", "nav-item")
                btn.setProperty("active", "false")
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda checked=False, k=key: self._on_btn_clicked(k))
                self._nav_buttons[key] = btn
                self._nav_layout.addWidget(btn)

        self._nav_layout.addStretch()
        scroll.setWidget(nav_container)
        main_layout.addWidget(scroll)

        # Bottom section: Theme Switcher & Version
        bottom_box = QVBoxLayout()
        bottom_box.setSpacing(8)

        self._btn_theme = QPushButton("🌙  Dark Theme")
        self._btn_theme.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_theme.clicked.connect(self._toggle_theme)
        bottom_box.addWidget(self._btn_theme)

        lbl_ver = QLabel("v1.0.0 • Academic Edition")
        lbl_ver.setStyleSheet("font-size: 10px; color: #64748b; text-align: center;")
        lbl_ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bottom_box.addWidget(lbl_ver)

        main_layout.addLayout(bottom_box)

        # Listen to theme updates to refresh theme toggle button label
        ThemeManager.instance().theme_changed.connect(self._update_theme_label)

    def _on_btn_clicked(self, key: str) -> None:
        self.set_active_page(key)
        self.navigation_requested.emit(key)

    def set_active_page(self, active_key: str) -> None:
        """Updates visual active property on navigation buttons."""
        for key, btn in self._nav_buttons.items():
            is_active = (key == active_key)
            btn.setProperty("active", "true" if is_active else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _toggle_theme(self) -> None:
        ThemeManager.instance().toggle_theme()

    def _update_theme_label(self, mode: str) -> None:
        if mode == "dark":
            self._btn_theme.setText("🌙  Dark Theme")
        else:
            self._btn_theme.setText("☀️  Light Theme")

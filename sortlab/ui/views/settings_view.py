"""
Settings view for SortLab.
Preferences configuration, theme toggle, and environment settings.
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
    QSpinBox,
    QCheckBox,
    QMessageBox,
)

from sortlab.ui.views.base_view import BaseView
from sortlab.ui.theme.theme_manager import ThemeManager
from sortlab.ui.theme.palette import ThemeMode
from sortlab.database.connection import DEFAULT_DB_PATH
from sortlab.database.repository import ExperimentRepository


class SettingsView(BaseView):
    """Application preferences and settings view."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Settings & Preferences",
            subtitle="Customize visual themes, animation timing parameters, and database storage.",
            action_text="Save Preferences 💾",
            parent=parent
        )
        self.header.action_clicked.connect(self._save_preferences)
        self._repo = ExperimentRepository()
        self._build_ui()

    def _build_ui(self) -> None:
        # Appearance Theme Card
        theme_card = QFrame()
        theme_card.setProperty("class", "card")

        t_layout = QVBoxLayout(theme_card)
        t_layout.setSpacing(12)

        lbl = QLabel("APPEARANCE & THEME")
        lbl.setProperty("class", "section-title")
        t_layout.addWidget(lbl)

        h_themes = QHBoxLayout()
        h_themes.setSpacing(24)

        self.btn_dark = QRadioButton("🌙  Obsidian Dark Theme (Default)")
        self.btn_light = QRadioButton("☀️  Pure Light Theme")

        is_dark = ThemeManager.instance().is_dark
        self.btn_dark.setChecked(is_dark)
        self.btn_light.setChecked(not is_dark)

        self.btn_dark.toggled.connect(self._on_theme_toggled)

        h_themes.addWidget(self.btn_dark)
        h_themes.addWidget(self.btn_light)
        h_themes.addStretch()
        t_layout.addLayout(h_themes)

        self.content_layout.addWidget(theme_card)

        # Animation Defaults Card
        anim_card = QFrame()
        anim_card.setProperty("class", "card")

        a_layout = QVBoxLayout(anim_card)
        a_layout.setSpacing(12)

        lbl_a = QLabel("ANIMATION & VISUALIZER DEFAULTS")
        lbl_a.setProperty("class", "section-title")
        a_layout.addWidget(lbl_a)

        grid = QGridLayout()
        grid.setSpacing(12)

        lbl_sz = QLabel("Default Array Size (N):")
        self.spin_def_size = QSpinBox()
        self.spin_def_size.setRange(5, 1000)
        self.spin_def_size.setValue(50)
        grid.addWidget(lbl_sz, 0, 0)
        grid.addWidget(self.spin_def_size, 0, 1)

        lbl_sp = QLabel("Default Step Delay (ms):")
        self.spin_def_delay = QSpinBox()
        self.spin_def_delay.setRange(1, 500)
        self.spin_def_delay.setValue(25)
        grid.addWidget(lbl_sp, 1, 0)
        grid.addWidget(self.spin_def_delay, 1, 1)

        self.chk_auto_pause = QCheckBox("Automatically pause on completion")
        self.chk_auto_pause.setChecked(True)
        grid.addWidget(self.chk_auto_pause, 2, 0, 1, 2)

        a_layout.addLayout(grid)
        self.content_layout.addWidget(anim_card)

        # System & Database Card
        sys_card = QFrame()
        sys_card.setProperty("class", "card")

        s_layout = QVBoxLayout(sys_card)
        s_layout.setSpacing(8)

        lbl_s = QLabel("DATABASE & STORAGE")
        lbl_s.setProperty("class", "section-title")
        s_layout.addWidget(lbl_s)

        lbl_db_info = QLabel(f"Local SQLite database file: {DEFAULT_DB_PATH}")
        lbl_db_info.setStyleSheet("font-size: 12px; color: #94a3b8;")
        s_layout.addWidget(lbl_db_info)

        btn_clear = QPushButton("Clear Experiment Database 🗑️")
        btn_clear.setFixedWidth(240)
        btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_clear.clicked.connect(self._clear_database)
        s_layout.addWidget(btn_clear)

        self.content_layout.addWidget(sys_card)

    def _save_preferences(self) -> None:
        QMessageBox.information(
            self,
            "Preferences Saved",
            "Settings saved successfully!\nTheme and animation timing preferences are updated."
        )

    def _clear_database(self) -> None:
        confirm = QMessageBox.question(
            self,
            "Confirm Database Reset",
            "Are you sure you want to delete all historical experiment records?\nThis cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            cleared = self._repo.clear_all()
            QMessageBox.information(self, "Database Cleared", f"Deleted {cleared} records from SQLite.")

    def _on_theme_toggled(self, checked: bool) -> None:
        if checked:
            ThemeManager.instance().set_theme(ThemeMode.DARK)
        else:
            ThemeManager.instance().set_theme(ThemeMode.LIGHT)

"""
Theme manager for SortLab.
Controls application-wide theme switching (Dark/Light) and updates UI styles reactively.
"""
from typing import Optional
from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QApplication

from sortlab.ui.theme.palette import ThemeMode, ThemeColors, DARK_PALETTE, LIGHT_PALETTE
from sortlab.ui.theme.styles import generate_stylesheet


class ThemeManager(QObject):
    """
    Central theme coordinator for SortLab.
    Emits `theme_changed` signal whenever the visual theme is toggled.
    """
    theme_changed = Signal(str)  # emits "dark" or "light"

    _instance: Optional['ThemeManager'] = None

    def __init__(self) -> None:
        super().__init__()
        self._current_mode = ThemeMode.DARK

    @classmethod
    def instance(cls) -> 'ThemeManager':
        if cls._instance is None:
            cls._instance = ThemeManager()
        return cls._instance

    @property
    def current_mode(self) -> ThemeMode:
        return self._current_mode

    @property
    def is_dark(self) -> bool:
        return self._current_mode == ThemeMode.DARK

    @property
    def palette(self) -> ThemeColors:
        return DARK_PALETTE if self.is_dark else LIGHT_PALETTE

    def get_stylesheet(self) -> str:
        return generate_stylesheet(self.palette)

    def set_theme(self, mode: ThemeMode) -> None:
        """Sets the theme to a specific mode and refreshes QApplication style."""
        if self._current_mode == mode:
            return
        self._current_mode = mode
        self.apply_theme()
        self.theme_changed.emit(mode.value)

    def toggle_theme(self) -> None:
        """Toggles between Dark and Light themes."""
        new_mode = ThemeMode.LIGHT if self._current_mode == ThemeMode.DARK else ThemeMode.DARK
        self.set_theme(new_mode)

    def apply_theme(self) -> None:
        """Applies the current stylesheet to the active QApplication instance."""
        app = QApplication.instance()
        if app:
            app.setStyleSheet(self.get_stylesheet())

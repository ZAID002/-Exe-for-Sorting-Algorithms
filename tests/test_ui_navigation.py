"""
Automated tests for MainWindow, Sidebar Navigation, and ThemeManager.
"""
import os
import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtWidgets import QApplication
from sortlab.ui.main_window import MainWindow
from sortlab.ui.theme.theme_manager import ThemeManager
from sortlab.ui.theme.palette import ThemeMode


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_main_window_creation(qapp):
    win = MainWindow()
    assert win is not None
    assert win.windowTitle() == "SortLab – Sorting Algorithm Visualizer & Performance Analyzer"
    assert len(win._views) == 12


def test_navigation_across_all_12_modules(qapp):
    win = MainWindow()
    views = [
        "dashboard", "playground", "algorithm_select", "visualization",
        "comparison", "race", "complexity", "dataset",
        "learning", "reports", "history", "settings"
    ]

    for v in views:
        win.navigate_to(v)
        assert win.stack.currentWidget() == win._views[v]


def test_theme_manager_switching(qapp):
    tm = ThemeManager.instance()
    tm.set_theme(ThemeMode.DARK)
    assert tm.is_dark
    assert "background-color" in tm.get_stylesheet()

    tm.set_theme(ThemeMode.LIGHT)
    assert not tm.is_dark
    assert "background-color" in tm.get_stylesheet()

    # Reset back to dark
    tm.set_theme(ThemeMode.DARK)
    assert tm.is_dark

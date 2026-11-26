"""
SortLab: Application Entry Point & Bootstrapper.
"""
import sys
import os
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from sortlab.ui.main_window import MainWindow
from sortlab.ui.theme.theme_manager import ThemeManager
from sortlab.utils.logger import setup_logger, setup_global_exception_handler, get_logger


def run_app() -> int:
    """Initializes logging, applies theme, creates MainWindow, and starts Qt event loop."""
    # 1. Setup logging & global error trap
    logger = setup_logger()
    setup_global_exception_handler()
    logger.info("Starting SortLab...")

    # 2. Create Qt Application
    app = QApplication(sys.argv)
    app.setApplicationName("SortLab")
    app.setOrganizationName("SortLab AOA")
    app.setApplicationVersion("1.0.0")

    # Set Application Icon
    assets_dir = os.path.join(os.path.dirname(__file__), "assets")
    icon_path = os.path.join(assets_dir, "sortlab.ico")
    if not os.path.exists(icon_path):
        icon_path = os.path.join(assets_dir, "sortlab.png")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    # 3. Apply default modern dark theme
    ThemeManager.instance().apply_theme()

    # 4. Create and display main window
    window = MainWindow()
    window.show()

    logger.info("SortLab MainWindow rendered and event loop active.")
    return app.exec()


if __name__ == "__main__":
    sys.exit(run_app())

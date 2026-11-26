"""
Application logging, telemetry, and unhandled exception handling for SortLab.
"""
import logging
import os
import sys
import traceback
from logging.handlers import RotatingFileHandler
from typing import Optional


LOGGER_NAME = "SortLab"
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "logs")
LOG_FILE = os.path.join(LOG_DIR, "sortlab.log")


def setup_logger(log_level: int = logging.INFO) -> logging.Logger:
    """Configures the root SortLab logger with both file and console handlers."""
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(log_level)

    # Avoid adding duplicate handlers if already initialized
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)s] [%(name)s:%(module)s]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Rotating File Handler (Max 5MB, keep 3 backups)
    try:
        file_handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=5 * 1024 * 1024,
            backupCount=3,
            encoding="utf-8"
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Warning: Could not configure file logger at {LOG_FILE}: {e}")

    logger.info("SortLab logging initialized successfully.")
    return logger


def get_logger(module_name: Optional[str] = None) -> logging.Logger:
    """Returns a namespaced child logger."""
    base_logger = logging.getLogger(LOGGER_NAME)
    if module_name:
        return base_logger.getChild(module_name)
    return base_logger


def setup_global_exception_handler() -> None:
    """
    Installs a sys.excepthook that logs uncaught exceptions to file
    and shows an informative message dialog if PySide6 is loaded.
    """
    logger = get_logger("CrashHandler")

    def handle_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return

        err_msg = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
        logger.critical(f"Uncaught exception encountered:\n{err_msg}")

        try:
            from PySide6.QtWidgets import QMessageBox, QApplication
            if QApplication.instance():
                box = QMessageBox()
                box.setIcon(QMessageBox.Icon.Critical)
                box.setWindowTitle("SortLab - Unexpected Error")
                box.setText("An unexpected error occurred.")
                box.setInformativeText(str(exc_value))
                box.setDetailedText(err_msg)
                box.exec()
        except Exception:
            pass

    sys.excepthook = handle_exception

"""
QSS Stylesheet generator for SortLab.
Produces sleek, consistent, modern desktop styling for both Dark and Light themes.
"""
from sortlab.ui.theme.palette import ThemeColors


def generate_stylesheet(c: ThemeColors) -> str:
    """Generates a complete Qt QSS stylesheet given a ThemeColors palette."""
    return f"""
    /* Global Application Styles */
    QMainWindow {{
        background-color: {c.bg_app};
    }}

    QWidget {{
        color: {c.text_primary};
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif;
        font-size: 13px;
    }}

    /* Viewport / Scroll Area Background */
    QScrollArea {{
        background-color: transparent;
        border: none;
    }}

    QScrollArea > QWidget > QWidget {{
        background-color: transparent;
    }}

    /* Card Panels & Containers */
    QFrame[class="card"] {{
        background-color: {c.bg_card};
        border: 1px solid {c.border_card};
        border-radius: 12px;
        padding: 16px;
    }}

    QFrame[class="card"]:hover {{
        border: 1px solid {c.border_focus};
    }}

    QFrame[class="stat-box"] {{
        background-color: {c.bg_card};
        border: 1px solid {c.border_card};
        border-radius: 10px;
        padding: 12px;
    }}

    /* Sidebar Navigation */
    QFrame#sidebar {{
        background-color: {c.bg_sidebar};
        border-right: 1px solid {c.border_subtle};
    }}

    /* Nav Item Buttons in Sidebar */
    QPushButton[class="nav-item"] {{
        background-color: transparent;
        color: {c.text_secondary};
        border: none;
        border-radius: 8px;
        text-align: left;
        padding: 10px 14px;
        font-size: 13px;
        font-weight: 500;
    }}

    QPushButton[class="nav-item"]:hover {{
        background-color: {c.bg_card_hover};
        color: {c.text_primary};
    }}

    QPushButton[class="nav-item"][active="true"] {{
        background-color: {c.bg_active_nav};
        color: {c.primary};
        font-weight: 600;
        border-left: 3px solid {c.primary};
    }}

    /* Header Bar */
    QFrame#headerBar {{
        background-color: {c.bg_header};
        border-bottom: 1px solid {c.border_subtle};
        padding: 8px 24px;
    }}

    /* Typography Classes */
    QLabel[class="page-title"] {{
        font-size: 22px;
        font-weight: 700;
        color: {c.text_primary};
    }}

    QLabel[class="page-subtitle"] {{
        font-size: 13px;
        color: {c.text_secondary};
    }}

    QLabel[class="section-title"] {{
        font-size: 16px;
        font-weight: 600;
        color: {c.text_primary};
        margin-top: 8px;
        margin-bottom: 4px;
    }}

    QLabel[class="stat-value"] {{
        font-size: 24px;
        font-weight: 700;
        color: {c.text_primary};
    }}

    QLabel[class="stat-label"] {{
        font-size: 12px;
        font-weight: 500;
        color: {c.text_muted};
        text-transform: uppercase;
    }}

    QLabel[class="badge"] {{
        background-color: {c.bg_input};
        color: {c.primary};
        border: 1px solid {c.border_card};
        border-radius: 6px;
        padding: 3px 8px;
        font-size: 11px;
        font-weight: 600;
    }}

    /* Buttons */
    QPushButton {{
        background-color: {c.bg_card};
        color: {c.text_primary};
        border: 1px solid {c.border_card};
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 500;
    }}

    QPushButton:hover {{
        background-color: {c.bg_card_hover};
        border-color: {c.border_focus};
    }}

    QPushButton:pressed {{
        background-color: {c.bg_input};
    }}

    QPushButton:disabled {{
        background-color: {c.bg_input};
        color: {c.text_muted};
        border-color: {c.border_subtle};
    }}

    QPushButton[class="btn-primary"] {{
        background-color: {c.primary};
        color: {c.text_on_primary};
        border: 1px solid {c.primary_hover};
        font-weight: 600;
    }}

    QPushButton[class="btn-primary"]:hover {{
        background-color: {c.primary_hover};
    }}

    QPushButton[class="btn-primary"]:pressed {{
        background-color: {c.primary_pressed};
    }}

    QPushButton[class="btn-accent"] {{
        background-color: {c.accent};
        color: #ffffff;
        border: none;
        font-weight: 600;
    }}

    /* Inputs, SpinBoxes & Dropdowns */
    QLineEdit, QSpinBox, QComboBox {{
        background-color: {c.bg_input};
        color: {c.text_primary};
        border: 1px solid {c.border_card};
        border-radius: 8px;
        padding: 6px 12px;
        selection-background-color: {c.primary};
    }}

    QLineEdit:focus, QSpinBox:focus, QComboBox:focus {{
        border: 1px solid {c.border_focus};
    }}

    QComboBox::drop-down {{
        border: none;
        width: 24px;
    }}

    QComboBox QAbstractItemView {{
        background-color: {c.bg_card};
        border: 1px solid {c.border_card};
        selection-background-color: {c.primary};
        selection-color: {c.text_on_primary};
        padding: 4px;
        outline: none;
    }}

    /* Sliders */
    QSlider::groove:horizontal {{
        height: 6px;
        background: {c.bg_input};
        border-radius: 3px;
        border: 1px solid {c.border_card};
    }}

    QSlider::sub-page:horizontal {{
        background: {c.primary};
        border-radius: 3px;
    }}

    QSlider::handle:horizontal {{
        background: {c.text_primary};
        border: 2px solid {c.primary};
        width: 16px;
        margin-top: -6px;
        margin-bottom: -6px;
        border-radius: 8px;
    }}

    QSlider::handle:horizontal:hover {{
        background: {c.primary_hover};
    }}

    /* Progress Bar */
    QProgressBar {{
        background-color: {c.bg_input};
        border: 1px solid {c.border_card};
        border-radius: 6px;
        text-align: center;
        color: {c.text_primary};
        font-weight: 600;
        font-size: 11px;
    }}

    QProgressBar::chunk {{
        background-color: {c.primary};
        border-radius: 5px;
    }}

    /* Custom Sleek Scrollbars */
    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 0px;
    }}

    QScrollBar::handle:vertical {{
        background: {c.border_card};
        min-height: 24px;
        border-radius: 4px;
    }}

    QScrollBar::handle:vertical:hover {{
        background: {c.text_muted};
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QScrollBar:horizontal {{
        background: transparent;
        height: 8px;
        margin: 0px;
    }}

    QScrollBar::handle:horizontal {{
        background: {c.border_card};
        min-width: 24px;
        border-radius: 4px;
    }}

    QScrollBar::handle:horizontal:hover {{
        background: {c.text_muted};
    }}

    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}

    /* Status Bar */
    QStatusBar {{
        background-color: {c.bg_header};
        border-top: 1px solid {c.border_subtle};
        color: {c.text_secondary};
        font-size: 11px;
    }}

    /* Tooltips */
    QToolTip {{
        background-color: {c.bg_card};
        color: {c.text_primary};
        border: 1px solid {c.border_card};
        padding: 6px 10px;
        border-radius: 6px;
        font-size: 12px;
    }}
    """

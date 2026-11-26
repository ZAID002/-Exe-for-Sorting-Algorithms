"""
Color tokens and palette definitions for SortLab Dark and Light themes.
"""
from dataclasses import dataclass
from enum import Enum


class ThemeMode(Enum):
    DARK = "dark"
    LIGHT = "light"


@dataclass(frozen=True)
class ThemeColors:
    # Backgrounds
    bg_app: str
    bg_sidebar: str
    bg_header: str
    bg_card: str
    bg_card_hover: str
    bg_input: str
    bg_active_nav: str

    # Borders & Dividers
    border_subtle: str
    border_card: str
    border_focus: str

    # Typography
    text_primary: str
    text_secondary: str
    text_muted: str
    text_on_primary: str

    # Brand & Interactive
    primary: str
    primary_hover: str
    primary_pressed: str
    accent: str

    # Semantic Status
    success: str
    warning: str
    danger: str
    info: str


DARK_PALETTE = ThemeColors(
    bg_app="#0b0f19",           # Very deep obsidian slate
    bg_sidebar="#0f172a",       # Slate 900
    bg_header="#0f172a",        # Slate 900 header
    bg_card="#1e293b",          # Slate 800
    bg_card_hover="#273549",    # Slate 750
    bg_input="#161f30",         # Dark input inset
    bg_active_nav="#1e293b",     # Highlighted nav container

    border_subtle="#1e293b",
    border_card="#334155",      # Slate 700
    border_focus="#3b82f6",     # Blue 500

    text_primary="#f8fafc",     # Slate 50
    text_secondary="#94a3b8",   # Slate 400
    text_muted="#64748b",       # Slate 500
    text_on_primary="#ffffff",

    primary="#3b82f6",          # Vibrant Blue
    primary_hover="#2563eb",
    primary_pressed="#1d4ed8",
    accent="#6366f1",           # Indigo accent

    success="#10b981",          # Emerald
    warning="#f59e0b",          # Amber
    danger="#ef4444",           # Rose/Red
    info="#06b6d4",             # Cyan
)

LIGHT_PALETTE = ThemeColors(
    bg_app="#f1f5f9",           # Slate 100
    bg_sidebar="#ffffff",       # Pure white sidebar
    bg_header="#ffffff",        # Pure white header
    bg_card="#ffffff",          # Card white
    bg_card_hover="#f8fafc",    # Card subtle hover
    bg_input="#f8fafc",         # Light input background
    bg_active_nav="#eff6ff",     # Light blue tint for active nav

    border_subtle="#e2e8f0",    # Slate 200
    border_card="#cbd5e1",      # Slate 300
    border_focus="#2563eb",     # Blue 600

    text_primary="#0f172a",     # Slate 900
    text_secondary="#475569",   # Slate 600
    text_muted="#94a3b8",       # Slate 400
    text_on_primary="#ffffff",

    primary="#2563eb",          # Vivid Blue
    primary_hover="#1d4ed8",
    primary_pressed="#1e40af",
    accent="#4f46e5",           # Indigo accent

    success="#059669",          # Emerald
    warning="#d97706",          # Amber
    danger="#dc2626",           # Crimson
    info="#0891b2",             # Cyan
)

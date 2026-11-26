"""
Dashboard view for SortLab.
Provides a comprehensive overview of algorithms, quick launch actions, and system status.
"""
from typing import Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
)

from sortlab.ui.views.base_view import BaseView
from sortlab.ui.widgets.stat_card import StatCard
from sortlab.database.repository import ExperimentRepository


class DashboardView(BaseView):
    """Initial dashboard presenting system overview, stats, and algorithm directory."""
    navigate_requested = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Dashboard",
            subtitle="Overview of sorting algorithms, performance benchmarks, and analytical tools.",
            action_text="Launch Playground 🧪",
            parent=parent
        )

        self.header.action_clicked.connect(lambda: self.navigate_requested.emit("playground"))
        self._build_dashboard()

    def _build_dashboard(self) -> None:
        # 1. Welcome Banner Card
        self._build_welcome_banner()

        # 2. Key Metric Summary Cards
        self._build_metric_cards()

        # 3. Algorithm Directory Grid
        self._build_algorithm_directory()

        # 4. System & Academic Status Panel
        self._build_system_status()

    def _build_welcome_banner(self) -> None:
        banner = QFrame()
        banner.setProperty("class", "card")
        banner.setStyleSheet(
            "background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e293b, stop:1 #0f172a); "
            "border: 1px solid #3b82f6; border-radius: 12px;"
        )

        layout = QHBoxLayout(banner)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(20)

        text_box = QVBoxLayout()
        text_box.setSpacing(6)

        title = QLabel("Welcome to SortLab – Analysis of Algorithms Suite")
        title.setStyleSheet("font-size: 20px; font-weight: 800; color: #f8fafc;")
        text_box.addWidget(title)

        desc = QLabel(
            "An educational desktop laboratory for observing micro-step sorting operations, "
            "evaluating Big-O complexity curves, running competitive multi-algorithm races, "
            "and generating publication-grade performance reports."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("font-size: 13px; color: #94a3b8; line-height: 1.4;")
        text_box.addWidget(desc)

        # Quick action button row inside banner
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)
        btn_row.setContentsMargins(0, 8, 0, 0)

        btn_playground = QPushButton("🧪  Sorting Playground")
        btn_playground.setProperty("class", "btn-primary")
        btn_playground.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_playground.clicked.connect(lambda: self.navigate_requested.emit("playground"))
        btn_row.addWidget(btn_playground)

        btn_compare = QPushButton("⚖️  Algorithm Comparison")
        btn_compare.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_compare.clicked.connect(lambda: self.navigate_requested.emit("comparison"))
        btn_row.addWidget(btn_compare)

        btn_race = QPushButton("🏁  Sorting Race")
        btn_race.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_race.clicked.connect(lambda: self.navigate_requested.emit("race"))
        btn_row.addWidget(btn_race)

        btn_learn = QPushButton("📚  Learning Center")
        btn_learn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_learn.clicked.connect(lambda: self.navigate_requested.emit("learning"))
        btn_row.addWidget(btn_learn)

        btn_row.addStretch()
        text_box.addLayout(btn_row)

        layout.addLayout(text_box)
        self.content_layout.addWidget(banner)

    def _build_metric_cards(self) -> None:
        grid = QGridLayout()
        grid.setSpacing(16)

        repo = ExperimentRepository()
        run_count = repo.count()

        c1 = StatCard("Algorithms", "9 Implemented", "Comparison & Non-comparison", "📑")
        c2 = StatCard("Visualizer", "60 FPS", "Custom QPainter Engine", "⚡")
        c3 = StatCard("Timing Precision", "Nanoseconds", "time.perf_counter_ns()", "⏱️")
        c4 = StatCard("History Logging", f"{run_count} Runs Logged", "SQLite 3 Database", "💾")

        grid.addWidget(c1, 0, 0)
        grid.addWidget(c2, 0, 1)
        grid.addWidget(c3, 0, 2)
        grid.addWidget(c4, 0, 3)

        self.content_layout.addLayout(grid)

    def _build_algorithm_directory(self) -> None:
        lbl_section = QLabel("CORE ALGORITHM DIRECTORY")
        lbl_section.setProperty("class", "section-title")
        self.content_layout.addWidget(lbl_section)

        grid = QGridLayout()
        grid.setSpacing(16)

        algos = [
            ("Bubble Sort", "O(n²)", "In-Place", "Stable", "Simple adjacent pair swapping algorithm.", "bubble_sort"),
            ("Selection Sort", "O(n²)", "In-Place", "Unstable", "Repeatedly locates minimum and places in front.", "selection_sort"),
            ("Insertion Sort", "O(n²)", "In-Place", "Stable", "Efficient on nearly sorted arrays O(n) best-case.", "insertion_sort"),
            ("Merge Sort", "O(n log n)", "O(n) Space", "Stable", "Classic divide-and-conquer with predictable timing.", "merge_sort"),
            ("Quick Sort", "O(n log n)", "O(log n) Space", "Unstable", "High-performance partition sorting with pivot selection.", "quick_sort"),
            ("Heap Sort", "O(n log n)", "In-Place", "Unstable", "Priority-queue based sort utilizing a binary max/min-heap.", "heap_sort"),
            ("Shell Sort", "O(n¹.³ - n²)", "In-Place", "Unstable", "Diminishing gap sequence insertion sort optimization.", "shell_sort"),
            ("Counting Sort", "O(n + k)", "O(k) Space", "Stable", "Non-comparative integer sorting based on frequency counts.", "counting_sort"),
            ("Radix Sort (LSD)", "O(n · k)", "O(n + k) Space", "Stable", "Digit-by-digit distribution sorting using buckets.", "radix_sort"),
        ]

        for i, (name, comp, space, stability, desc, key) in enumerate(algos):
            row = i // 3
            col = i % 3

            card = QFrame()
            card.setProperty("class", "card")

            c_layout = QVBoxLayout(card)
            c_layout.setContentsMargins(14, 14, 14, 14)
            c_layout.setSpacing(8)

            # Name & Complexity Badge
            h_top = QHBoxLayout()
            lbl_name = QLabel(name)
            lbl_name.setStyleSheet("font-size: 14px; font-weight: 700; color: #f8fafc;")
            h_top.addWidget(lbl_name)
            h_top.addStretch()

            lbl_badge = QLabel(comp)
            lbl_badge.setProperty("class", "badge")
            h_top.addWidget(lbl_badge)
            c_layout.addLayout(h_top)

            # Meta row (Space & Stability)
            h_meta = QHBoxLayout()
            lbl_space = QLabel(f"Space: {space}")
            lbl_space.setStyleSheet("font-size: 11px; color: #64748b;")
            h_meta.addWidget(lbl_space)

            lbl_stab = QLabel(f"• {stability}")
            lbl_stab.setStyleSheet("font-size: 11px; color: #10b981;" if stability == "Stable" else "font-size: 11px; color: #f59e0b;")
            h_meta.addWidget(lbl_stab)
            h_meta.addStretch()
            c_layout.addLayout(h_meta)

            # Description
            lbl_desc = QLabel(desc)
            lbl_desc.setWordWrap(True)
            lbl_desc.setStyleSheet("font-size: 12px; color: #94a3b8;")
            c_layout.addWidget(lbl_desc)

            # Action button
            btn_launch = QPushButton("Inspect in Selection 📑")
            btn_launch.setStyleSheet("font-size: 11px; padding: 5px 10px; margin-top: 4px;")
            btn_launch.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_launch.clicked.connect(lambda checked=False, k=key: self.navigate_requested.emit("algorithm_select"))
            c_layout.addWidget(btn_launch)

            grid.addWidget(card, row, col)

        self.content_layout.addLayout(grid)

    def _build_system_status(self) -> None:
        lbl_sec = QLabel("SYSTEM & WORKSPACE STATUS")
        lbl_sec.setProperty("class", "section-title")
        self.content_layout.addWidget(lbl_sec)

        panel = QFrame()
        panel.setProperty("class", "card")

        layout = QHBoxLayout(panel)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(20)

        items = [
            ("Runtime Engine", "Python 3.14 (Virtual Environment)"),
            ("GUI Subsystem", "PySide6 (Qt 6.12)"),
            ("Graph Engine", "PyQtGraph 0.14"),
            ("Analysis Core", "NumPy & SciPy Ready"),
            ("Status", "Operational 🟢"),
        ]

        for title, val in items:
            box = QVBoxLayout()
            box.setSpacing(2)
            lbl_t = QLabel(title.upper())
            lbl_t.setProperty("class", "stat-label")
            lbl_v = QLabel(val)
            lbl_v.setStyleSheet("font-size: 12px; font-weight: 600; color: #f8fafc;")
            box.addWidget(lbl_t)
            box.addWidget(lbl_v)
            layout.addLayout(box)

        layout.addStretch()
        self.content_layout.addWidget(panel)

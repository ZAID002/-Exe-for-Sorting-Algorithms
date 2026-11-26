"""
Algorithm Details Panel widget for SortLab.
Displays all 8 core theoretical complexity traits, detailed explanations,
formatted pseudocode, and an advantages/disadvantages comparison grid.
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
    QPlainTextEdit,
)

from sortlab.core.algorithms.base import BaseSortAlgorithm, AlgorithmMetadata


class AlgorithmDetailsPanel(QFrame):
    """
    Comprehensive theoretical and pedagogical reference panel for an algorithm.
    """

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setProperty("class", "card")

        self._init_ui()

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 14, 16, 14)
        main_layout.setSpacing(14)

        # Title & Category Bar
        top_bar = QHBoxLayout()
        self.lbl_title = QLabel("ALGORITHM SPECIFICATIONS")
        self.lbl_title.setProperty("class", "section-title")
        top_bar.addWidget(self.lbl_title)
        top_bar.addStretch()

        self.lbl_category = QLabel("Category")
        self.lbl_category.setProperty("class", "badge")
        top_bar.addWidget(self.lbl_category)
        main_layout.addLayout(top_bar)

        # 1. 8 Core Theoretical Traits Grid (2 rows x 4 cols)
        traits_frame = QFrame()
        traits_frame.setStyleSheet(
            "background-color: #161f30; border: 1px solid #334155; border-radius: 8px; padding: 10px;"
        )
        self.grid_traits = QGridLayout(traits_frame)
        self.grid_traits.setSpacing(12)

        # Labels for 8 traits
        self.trait_labels = {}
        trait_names = [
            ("best_case", "1. BEST-CASE TIME", "O(n)"),
            ("avg_case", "2. AVERAGE-CASE TIME", "O(n²)"),
            ("worst_case", "3. WORST-CASE TIME", "O(n²)"),
            ("space", "4. AUXILIARY SPACE", "O(1)"),
            ("stability", "5. STABILITY", "Stable"),
            ("in_place", "6. IN-PLACE SORT", "Yes"),
            ("comparison", "7. COMPARISON-BASED", "Yes"),
            ("adaptive", "8. ADAPTIVE", "Yes"),
        ]

        for i, (key, title, default_val) in enumerate(trait_names):
            row = i // 4
            col = i % 4

            box = QVBoxLayout()
            box.setSpacing(2)

            lbl_t = QLabel(title)
            lbl_t.setProperty("class", "stat-label")
            lbl_t.setStyleSheet("font-size: 10px; color: #64748b; font-weight: 700;")

            lbl_v = QLabel(default_val)
            lbl_v.setStyleSheet("font-size: 14px; font-weight: 700; color: #f8fafc;")

            box.addWidget(lbl_t)
            box.addWidget(lbl_v)
            self.trait_labels[key] = lbl_v

            self.grid_traits.addLayout(box, row, col)

        main_layout.addWidget(traits_frame)

        # 2. Detailed Complexity Explanation Card
        self.lbl_explanation = QLabel("Complexity explanation will appear here.")
        self.lbl_explanation.setWordWrap(True)
        self.lbl_explanation.setStyleSheet(
            "background-color: #0f172a; color: #94a3b8; font-size: 12px; line-height: 1.4; "
            "border: 1px solid #1e293b; border-radius: 8px; padding: 12px;"
        )
        main_layout.addWidget(self.lbl_explanation)

        # 3. Two-Column Pros and Cons
        h_pros_cons = QHBoxLayout()
        h_pros_cons.setSpacing(16)

        # Advantages Box
        box_adv = QFrame()
        box_adv.setStyleSheet("background-color: #0f172a; border: 1px solid #10b98144; border-radius: 8px; padding: 10px;")
        adv_layout = QVBoxLayout(box_adv)
        lbl_adv_title = QLabel("✅  KEY ADVANTAGES")
        lbl_adv_title.setStyleSheet("font-size: 12px; font-weight: 700; color: #10b981;")
        adv_layout.addWidget(lbl_adv_title)
        self.lbl_advantages = QLabel()
        self.lbl_advantages.setWordWrap(True)
        self.lbl_advantages.setStyleSheet("font-size: 11px; color: #cbd5e1; line-height: 1.4;")
        adv_layout.addWidget(self.lbl_advantages)
        h_pros_cons.addWidget(box_adv)

        # Disadvantages Box
        box_dis = QFrame()
        box_dis.setStyleSheet("background-color: #0f172a; border: 1px solid #ef444444; border-radius: 8px; padding: 10px;")
        dis_layout = QVBoxLayout(box_dis)
        lbl_dis_title = QLabel("⚠️  LIMITATIONS & DISADVANTAGES")
        lbl_dis_title.setStyleSheet("font-size: 12px; font-weight: 700; color: #ef4444;")
        dis_layout.addWidget(lbl_dis_title)
        self.lbl_disadvantages = QLabel()
        self.lbl_disadvantages.setWordWrap(True)
        self.lbl_disadvantages.setStyleSheet("font-size: 11px; color: #cbd5e1; line-height: 1.4;")
        dis_layout.addWidget(self.lbl_disadvantages)
        h_pros_cons.addWidget(box_dis)

        main_layout.addLayout(h_pros_cons)

        # 4. Formatted Pseudocode Viewer
        lbl_code_title = QLabel("ALGORITHM PSEUDOCODE")
        lbl_code_title.setProperty("class", "stat-label")
        main_layout.addWidget(lbl_code_title)

        self.txt_pseudocode = QPlainTextEdit()
        self.txt_pseudocode.setReadOnly(True)
        self.txt_pseudocode.setMaximumHeight(140)
        self.txt_pseudocode.setStyleSheet(
            "background-color: #0b0f19; color: #38bdf8; font-family: 'Consolas', monospace; "
            "font-size: 12px; border: 1px solid #1e293b; border-radius: 6px; padding: 10px;"
        )
        main_layout.addWidget(self.txt_pseudocode)

    def load_algorithm(self, algorithm: BaseSortAlgorithm) -> None:
        """Populates all fields with the metadata of the provided algorithm."""
        meta: AlgorithmMetadata = algorithm.metadata

        self.lbl_title.setText(f"{meta.name.upper()} – THEORETICAL PROFILE")
        self.lbl_category.setText(meta.category)

        # 1. Update 8 traits
        self.trait_labels["best_case"].setText(meta.best_case.value)
        self.trait_labels["best_case"].setStyleSheet("font-size: 14px; font-weight: 700; color: #10b981;")

        self.trait_labels["avg_case"].setText(meta.avg_case.value)
        self.trait_labels["avg_case"].setStyleSheet("font-size: 14px; font-weight: 700; color: #3b82f6;")

        self.trait_labels["worst_case"].setText(meta.worst_case.value)
        worst_color = "#ef4444" if "n²" in meta.worst_case.value else "#f59e0b"
        self.trait_labels["worst_case"].setStyleSheet(f"font-size: 14px; font-weight: 700; color: {worst_color};")

        self.trait_labels["space"].setText(meta.space_complexity.value)

        stab_str = "Stable" if meta.is_stable else "Unstable"
        self.trait_labels["stability"].setText(stab_str)
        self.trait_labels["stability"].setStyleSheet(
            f"font-size: 14px; font-weight: 700; color: {'#10b981' if meta.is_stable else '#f59e0b'};"
        )

        in_place_str = "Yes (In-Place)" if meta.is_in_place else "No (Auxiliary)"
        self.trait_labels["in_place"].setText(in_place_str)
        self.trait_labels["in_place"].setStyleSheet(
            f"font-size: 14px; font-weight: 700; color: {'#10b981' if meta.is_in_place else '#a855f7'};"
        )

        comp_str = "Comparison" if meta.is_comparison_based else "Non-Comparison"
        self.trait_labels["comparison"].setText(comp_str)

        adapt_str = "Adaptive" if meta.is_adaptive else "Non-Adaptive"
        self.trait_labels["adaptive"].setText(adapt_str)
        self.trait_labels["adaptive"].setStyleSheet(
            f"font-size: 14px; font-weight: 700; color: {'#10b981' if meta.is_adaptive else '#94a3b8'};"
        )

        # 2. Explanation
        self.lbl_explanation.setText(f"📖 Theoretical Analysis:\n{meta.complexity_explanation}")

        # 3. Advantages & Disadvantages
        adv_text = "\n".join(f"• {a}" for a in meta.advantages)
        self.lbl_advantages.setText(adv_text)

        dis_text = "\n".join(f"• {d}" for d in meta.disadvantages)
        self.lbl_disadvantages.setText(dis_text)

        # 4. Pseudocode
        self.txt_pseudocode.setPlainText(meta.pseudocode)

"""
Professional Dataset Configuration & Input Management Widget for SortLab.
Provides generator presets, custom comma/space text parsing, file import/export,
shuffle/reset/clear controls, and real-time distribution summaries.
"""
import os
from typing import Optional, List
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QComboBox,
    QSpinBox,
    QLineEdit,
    QPlainTextEdit,
    QTabWidget,
    QFileDialog,
    QMessageBox,
)

from sortlab.services.dataset_service import DatasetService
from sortlab.utils.constants import DistributionType, DEFAULT_ARRAY_SIZE, DEFAULT_MIN_VAL, DEFAULT_MAX_VAL


class DatasetConfigWidget(QFrame):
    """
    Comprehensive dataset input and generation control panel.
    Emits dataset_updated(list, dict) whenever data changes.
    """
    dataset_updated = Signal(list, dict)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setProperty("class", "card")

        self._service = DatasetService.instance()
        self._service.dataset_changed.connect(self._on_service_dataset_changed)

        self._init_ui()
        # Initialize preview with default data
        self._refresh_display(self._service.current_data, self._service.get_summary())

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 14, 16, 14)
        main_layout.setSpacing(12)

        # Header Title Row
        top_row = QHBoxLayout()
        lbl_title = QLabel("DATASET CONFIGURATION & INPUT MANAGEMENT")
        lbl_title.setProperty("class", "section-title")
        top_row.addWidget(lbl_title)
        top_row.addStretch()

        self.lbl_dist_badge = QLabel(f"Mode: {self._service.distribution_name}")
        self.lbl_dist_badge.setProperty("class", "badge")
        top_row.addWidget(self.lbl_dist_badge)
        main_layout.addLayout(top_row)

        # Tabbed Input Interface
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(
            "QTabWidget::pane { border: 1px solid #334155; border-radius: 8px; padding: 10px; background: #0f172a; }"
            "QTabBar::tab { background: #1e293b; color: #94a3b8; padding: 6px 14px; border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 4px; font-weight: 500; }"
            "QTabBar::tab:selected { background: #3b82f6; color: #ffffff; font-weight: 600; }"
        )

        # Tab 1: Dataset Generator
        tab_gen = QWidget()
        self._setup_generator_tab(tab_gen)
        self.tabs.addTab(tab_gen, "🎲  Preset Generator")

        # Tab 2: Custom Text Input
        tab_custom = QWidget()
        self._setup_custom_input_tab(tab_custom)
        self.tabs.addTab(tab_custom, "✍️  Custom Numbers")

        # Tab 3: File Management (Save / Load)
        tab_files = QWidget()
        self._setup_file_tab(tab_files)
        self.tabs.addTab(tab_files, "💾  Save / Load Files")

        main_layout.addWidget(self.tabs)

        # Action Toolbar (Shuffle, Reset, Reverse, Clear)
        action_bar = QHBoxLayout()
        action_bar.setSpacing(10)

        self.btn_shuffle = QPushButton("🔀  Shuffle")
        self.btn_shuffle.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_shuffle.clicked.connect(self._on_shuffle_clicked)
        action_bar.addWidget(self.btn_shuffle)

        self.btn_reverse = QPushButton("🔃  Invert / Reverse")
        self.btn_reverse.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_reverse.clicked.connect(self._on_reverse_clicked)
        action_bar.addWidget(self.btn_reverse)

        self.btn_reset = QPushButton("🔄  Reset to Original")
        self.btn_reset.setProperty("class", "btn-primary")
        self.btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_reset.clicked.connect(self._on_reset_clicked)
        action_bar.addWidget(self.btn_reset)

        self.btn_clear = QPushButton("🗑️  Clear")
        self.btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_clear.clicked.connect(self._on_clear_clicked)
        action_bar.addWidget(self.btn_clear)

        action_bar.addStretch()
        main_layout.addLayout(action_bar)

        # Real-time Stats & Value Preview Box
        self._setup_summary_and_preview(main_layout)

    def _setup_generator_tab(self, parent: QWidget) -> None:
        layout = QGridLayout(parent)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # 1. Distribution
        lbl_dist = QLabel("Distribution Pattern:")
        lbl_dist.setProperty("class", "stat-label")
        self.cmb_dist = QComboBox()
        self.cmb_dist.addItem(DistributionType.RANDOM.display_name, DistributionType.RANDOM)
        self.cmb_dist.addItem(DistributionType.NEARLY_SORTED.display_name, DistributionType.NEARLY_SORTED)
        self.cmb_dist.addItem(DistributionType.REVERSED.display_name, DistributionType.REVERSED)
        self.cmb_dist.addItem(DistributionType.ALREADY_SORTED.display_name, DistributionType.ALREADY_SORTED)
        self.cmb_dist.addItem(DistributionType.FEW_UNIQUE.display_name, DistributionType.FEW_UNIQUE)
        self.cmb_dist.addItem(DistributionType.GAUSSIAN.display_name, DistributionType.GAUSSIAN)
        layout.addWidget(lbl_dist, 0, 0)
        layout.addWidget(self.cmb_dist, 0, 1)

        # 2. Size (N)
        lbl_size = QLabel("Array Size (N):")
        lbl_size.setProperty("class", "stat-label")
        self.spin_size = QSpinBox()
        self.spin_size.setRange(5, 2000)
        self.spin_size.setValue(DEFAULT_ARRAY_SIZE)
        layout.addWidget(lbl_size, 0, 2)
        layout.addWidget(self.spin_size, 0, 3)

        # 3. Min Value (supports negative)
        lbl_min = QLabel("Min Value:")
        lbl_min.setProperty("class", "stat-label")
        self.spin_min = QSpinBox()
        self.spin_min.setRange(-10000, 10000)
        self.spin_min.setValue(DEFAULT_MIN_VAL)
        layout.addWidget(lbl_min, 1, 0)
        layout.addWidget(self.spin_min, 1, 1)

        # 4. Max Value (supports negative & positive)
        lbl_max = QLabel("Max Value:")
        lbl_max.setProperty("class", "stat-label")
        self.spin_max = QSpinBox()
        self.spin_max.setRange(-10000, 10000)
        self.spin_max.setValue(DEFAULT_MAX_VAL)
        layout.addWidget(lbl_max, 1, 2)
        layout.addWidget(self.spin_max, 1, 3)

        # 5. Generate Button
        self.btn_generate = QPushButton("Generate Dataset 🎲")
        self.btn_generate.setProperty("class", "btn-primary")
        self.btn_generate.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_generate.clicked.connect(self._on_generate_clicked)
        layout.addWidget(self.btn_generate, 2, 0, 1, 4)

    def _setup_custom_input_tab(self, parent: QWidget) -> None:
        layout = QVBoxLayout(parent)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        lbl_hint = QLabel("Enter custom numbers separated by commas, spaces, or semicolons (supports negative integers):")
        lbl_hint.setStyleSheet("font-size: 12px; color: #94a3b8;")
        layout.addWidget(lbl_hint)

        self.txt_custom = QPlainTextEdit()
        self.txt_custom.setPlaceholderText("e.g. 42, -15, 88, 3, 0, -99, 120, 15, -4, 50")
        self.txt_custom.setMaximumHeight(70)
        self.txt_custom.setStyleSheet(
            "background-color: #161f30; color: #f8fafc; font-family: 'Consolas', monospace; "
            "border: 1px solid #334155; border-radius: 6px; padding: 6px;"
        )
        layout.addWidget(self.txt_custom)

        # Validation status label
        self.lbl_custom_status = QLabel("Ready for input.")
        self.lbl_custom_status.setStyleSheet("font-size: 11px; color: #64748b;")
        layout.addWidget(self.lbl_custom_status)

        btn_row = QHBoxLayout()
        self.btn_apply_custom = QPushButton("Apply Custom Numbers ✍️")
        self.btn_apply_custom.setProperty("class", "btn-primary")
        self.btn_apply_custom.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_apply_custom.clicked.connect(self._on_apply_custom_clicked)
        btn_row.addWidget(self.btn_apply_custom)

        btn_fill_sample = QPushButton("Paste Negative & Positive Sample")
        btn_fill_sample.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_fill_sample.clicked.connect(lambda: self.txt_custom.setPlainText(
            "-45, 12, 88, -3, 0, 105, -72, 34, 18, -12, 55, 9, -1, 42"
        ))
        btn_row.addWidget(btn_fill_sample)
        btn_row.addStretch()

        layout.addLayout(btn_row)

    def _setup_file_tab(self, parent: QWidget) -> None:
        layout = QVBoxLayout(parent)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # Predefined benchmark presets
        lbl_preset = QLabel("PREDEFINED BENCHMARK CASES:")
        lbl_preset.setProperty("class", "stat-label")
        layout.addWidget(lbl_preset)

        self.cmb_benchmarks = QComboBox()
        self.cmb_benchmarks.addItem("-- Select a Predefined Benchmark Dataset --", None)
        self.cmb_benchmarks.addItem("Reversed Worst-Case Array (50 elements)", "worst_50")
        self.cmb_benchmarks.addItem("Nearly-Sorted Best-Case Array (100 elements)", "nearly_100")
        self.cmb_benchmarks.addItem("Duplicate-Heavy Array / Few Unique (60 elements)", "dup_60")
        self.cmb_benchmarks.addItem("Wide Dynamic Range (-500 to +500, 80 elements)", "range_80")
        self.cmb_benchmarks.addItem("Small Negative & Positive Array (15 elements)", "small_15")
        self.cmb_benchmarks.currentIndexChanged.connect(self._on_benchmark_preset_selected)
        layout.addWidget(self.cmb_benchmarks)

        # File Import & Export
        lbl_file = QLabel("FILE IMPORT & EXPORT:")
        lbl_file.setProperty("class", "stat-label")
        layout.addWidget(lbl_file)

        btn_box = QHBoxLayout()
        btn_box.setSpacing(10)

        self.btn_save_file = QPushButton("💾  Save Dataset to File (.JSON / .TXT)")
        self.btn_save_file.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save_file.clicked.connect(self._on_save_file_clicked)
        btn_box.addWidget(self.btn_save_file)

        self.btn_load_file = QPushButton("📂  Load Dataset from File (.JSON / .TXT)")
        self.btn_load_file.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_load_file.clicked.connect(self._on_load_file_clicked)
        btn_box.addWidget(self.btn_load_file)

        btn_box.addStretch()
        layout.addLayout(btn_box)

    def _setup_summary_and_preview(self, main_layout: QVBoxLayout) -> None:
        # Statistics Summary Bar
        stats_frame = QFrame()
        stats_frame.setStyleSheet(
            "background-color: #161f30; border: 1px solid #334155; border-radius: 8px; padding: 8px;"
        )
        s_layout = QHBoxLayout(stats_frame)
        s_layout.setContentsMargins(8, 4, 8, 4)
        s_layout.setSpacing(16)

        self.lbl_stat_size = QLabel("Size: 0")
        self.lbl_stat_range = QLabel("Range: [0..0]")
        self.lbl_stat_inv = QLabel("Inversions: 0")
        self.lbl_stat_entropy = QLabel("Entropy: 0.0 bits")
        self.lbl_stat_order = QLabel("Status: Unsorted")

        for lbl in [self.lbl_stat_size, self.lbl_stat_range, self.lbl_stat_inv, self.lbl_stat_entropy, self.lbl_stat_order]:
            lbl.setStyleSheet("font-size: 12px; font-weight: 600; color: #f8fafc;")
            s_layout.addWidget(lbl)

        s_layout.addStretch()
        main_layout.addWidget(stats_frame)

        # Current Values Preview String
        preview_box = QVBoxLayout()
        preview_box.setSpacing(4)
        lbl_prev_title = QLabel("CURRENT VALUES PREVIEW:")
        lbl_prev_title.setProperty("class", "stat-label")
        preview_box.addWidget(lbl_prev_title)

        self.txt_preview = QLineEdit()
        self.txt_preview.setReadOnly(True)
        self.txt_preview.setStyleSheet(
            "background-color: #0b0f19; color: #38bdf8; font-family: 'Consolas', monospace; "
            "font-size: 12px; border: 1px solid #1e293b; border-radius: 6px; padding: 6px;"
        )
        preview_box.addWidget(self.txt_preview)

        main_layout.addLayout(preview_box)

    # --- Slot Handlers ---

    def _on_generate_clicked(self) -> None:
        dist = self.cmb_dist.currentData()
        size = self.spin_size.value()
        min_v = self.spin_min.value()
        max_v = self.spin_max.value()

        if min_v > max_v:
            min_v, max_v = max_v, min_v
            self.spin_min.setValue(min_v)
            self.spin_max.setValue(max_v)

        self._service.generate(size=size, distribution=dist, min_val=min_v, max_val=max_v)

    def _on_apply_custom_clicked(self) -> None:
        raw_text = self.txt_custom.toPlainText().strip()
        if not raw_text:
            self.lbl_custom_status.setText("⚠️ Error: Input cannot be empty.")
            self.lbl_custom_status.setStyleSheet("font-size: 11px; color: #ef4444;")
            return

        res = self._service.parse_and_set_custom_text(raw_text)
        if res.is_valid and res.data:
            self.lbl_custom_status.setText(f"✓ Success: {len(res.data)} valid numbers loaded.")
            self.lbl_custom_status.setStyleSheet("font-size: 11px; color: #10b981;")
        else:
            self.lbl_custom_status.setText(f"⚠️ Error: {res.error_message}")
            self.lbl_custom_status.setStyleSheet("font-size: 11px; color: #ef4444;")

    def _on_benchmark_preset_selected(self, index: int) -> None:
        code = self.cmb_benchmarks.currentData()
        if not code:
            return

        if code == "worst_50":
            self._service.generate(size=50, distribution=DistributionType.REVERSED, min_val=1, max_val=200)
        elif code == "nearly_100":
            self._service.generate(size=100, distribution=DistributionType.NEARLY_SORTED, min_val=5, max_val=300)
        elif code == "dup_60":
            self._service.generate(size=60, distribution=DistributionType.FEW_UNIQUE, min_val=10, max_val=100)
        elif code == "range_80":
            self._service.generate(size=80, distribution=DistributionType.RANDOM, min_val=-500, max_val=500)
        elif code == "small_15":
            self._service.generate(size=15, distribution=DistributionType.RANDOM, min_val=-20, max_val=20)

        # Reset selection to prompt
        self.cmb_benchmarks.blockSignals(True)
        self.cmb_benchmarks.setCurrentIndex(0)
        self.cmb_benchmarks.blockSignals(False)

    def _on_shuffle_clicked(self) -> None:
        self._service.shuffle()

    def _on_reverse_clicked(self) -> None:
        self._service.reverse()

    def _on_reset_clicked(self) -> None:
        self._service.reset_to_original()

    def _on_clear_clicked(self) -> None:
        self._service.clear()

    def _on_save_file_clicked(self) -> None:
        filepath, filter_selected = QFileDialog.getSaveFileName(
            self,
            "Save Dataset",
            "sortlab_dataset.json",
            "JSON Files (*.json);;Text Files (*.txt);;All Files (*.*)"
        )
        if not filepath:
            return

        if filepath.endswith(".txt"):
            success = self._service.save_to_txt(filepath)
        else:
            success = self._service.save_to_json(filepath, description="Exported from SortLab")

        if success:
            QMessageBox.information(self, "Dataset Saved", f"Dataset saved successfully to:\n{filepath}")
        else:
            QMessageBox.critical(self, "Save Error", f"Failed to save dataset to:\n{filepath}")

    def _on_load_file_clicked(self) -> None:
        filepath, _ = QFileDialog.getOpenFileName(
            self,
            "Load Dataset",
            "",
            "Supported Datasets (*.json *.txt);;JSON Files (*.json);;Text Files (*.txt);;All Files (*.*)"
        )
        if not filepath:
            return

        if filepath.endswith(".txt"):
            res = self._service.load_from_txt(filepath)
        else:
            res = self._service.load_from_json(filepath)

        if res.is_valid:
            QMessageBox.information(self, "Dataset Loaded", f"Successfully loaded {len(res.data or [])} numbers from:\n{os.path.basename(filepath)}")
        else:
            QMessageBox.critical(self, "Load Error", f"Failed to load dataset:\n{res.error_message}")

    def _on_service_dataset_changed(self, data: List[int], summary: dict) -> None:
        self._refresh_display(data, summary)
        self.dataset_updated.emit(data, summary)

    def _refresh_display(self, data: List[int], summary: dict) -> None:
        n = len(data)
        self.lbl_dist_badge.setText(f"Mode: {summary.get('distribution_name', 'Custom')}")

        if n == 0:
            self.lbl_stat_size.setText("Size: 0")
            self.lbl_stat_range.setText("Range: [Empty]")
            self.lbl_stat_inv.setText("Inversions: 0")
            self.lbl_stat_entropy.setText("Entropy: 0.0 bits")
            self.lbl_stat_order.setText("Status: Empty")
            self.txt_preview.setText("[Empty Dataset]")
            return

        min_val = summary.get("min", min(data))
        max_val = summary.get("max", max(data))
        inv = summary.get("inversions", 0)
        ent = summary.get("entropy", 0.0)
        is_asc = summary.get("is_sorted_asc", False)
        is_desc = summary.get("is_sorted_desc", False)

        if is_asc:
            status_text = "🟢 Sorted (Ascending)"
        elif is_desc:
            status_text = "🟠 Sorted (Descending)"
        else:
            status_text = "⚪ Unsorted"

        self.lbl_stat_size.setText(f"Size: {n}")
        self.lbl_stat_range.setText(f"Range: [{min_val}..{max_val}]")
        self.lbl_stat_inv.setText(f"Inversions: {inv:,}")
        self.lbl_stat_entropy.setText(f"Entropy: {ent:.2f} bits")
        self.lbl_stat_order.setText(f"Status: {status_text}")

        # Format preview text: show first 40 items and ellipsis if large
        if n <= 50:
            preview_str = ", ".join(str(x) for x in data)
        else:
            head = ", ".join(str(x) for x in data[:30])
            tail = ", ".join(str(x) for x in data[-10:])
            preview_str = f"{head}, ... [{n - 40} more] ..., {tail}"

        self.txt_preview.setText(f"[{preview_str}]")

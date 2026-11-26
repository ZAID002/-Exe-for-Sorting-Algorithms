# -Exe-for-Sorting-Algorithms
# SortLab – Sorting Algorithm Visualizer & Performance Analyzer
*An Advanced Educational Desktop Application for Analysis of Algorithms (AOA)*

![SortLab Banner](sortlab/assets/sortlab.png)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![GUI-PySide6](https://img.shields.io/badge/GUI-PySide6%20(Qt6)-green.svg)](https://pypi.org/project/PySide6/)
[![Plots-PyQtGraph](https://img.shields.io/badge/Charts-PyQtGraph-orange.svg)](https://www.pyqtgraph.org/)
[![Reports-ReportLab](https://img.shields.io/badge/Reports-ReportLab%20PDF-red.svg)](https://www.reportlab.com/)
[![Database-SQLite3](https://img.shields.io/badge/Database-SQLite%203-lightgrey.svg)](https://www.sqlite.org/)
[![Tests-pytest](https://img.shields.io/badge/Tests-309%20Passed-brightgreen.svg)](https://docs.pytest.org/)
[![Platform-Windows](https://img.shields.io/badge/Platform-Windows%20x64-blue.svg)](https://www.microsoft.com/windows)

---

## 1. Executive Summary & Mission

**SortLab** is a specialized, production-quality educational desktop application developed for computer science students, educators, and software engineers studying **Analysis of Algorithms (AOA)**. 

While conventional sorting visualizers merely render pre-recorded or cosmetic animations, SortLab bridges theoretical Big-O complexity analysis and physical hardware behavior:
1. **Decoupled Dual-Mode Architecture**: Pure algorithmic code executes at full native CPU speed for nanosecond-precision benchmarking (`time.perf_counter_ns()`), while an event-driven generator pipeline streams operations to a 60 FPS double-buffered `QPainter` canvas.
2. **True Algorithmic Fidelity**: Implements all 9 core sorting algorithms from scratch—never wrapping Python's built-in `sorted()` or `list.sort()`.
3. **Comprehensive Invariant Metrics**: Accurately counts comparisons, explicit swaps, array writes, auxiliary buffer allocations, and recursion stack depth.
4. **Mathematical Disorder Profiling**: Integrates an $O(n \log n)$ inversion counter, Shannon entropy calculator, and PyQtGraph distribution histograms.
5. **Academic Persistence & Reporting**: Logs all historical runs into a local SQLite database and compiles publication-grade PDF performance summaries with embedded vector charts using ReportLab.

---

## 2. High-Level Software Architecture

SortLab is built using a **Layered Model-View-Controller / Presenter (MVC/MVP)** design pattern:

```mermaid
flowchart TD
    subgraph UI_Layer ["Presentation Layer (PySide6 & Qt6)"]
        MainWindow["MainWindow Shell & Modern Sidebar"]
        Views["12 Dedicated Module Views (Playground, Race, etc.)"]
        CanvasWidget["VisualizerCanvas (QPainter Double-Buffered)"]
        PlotWidgets["PyQtGraph Interactive Curves & Histograms"]
        ThemeEngine["ThemeManager (Obsidian Dark / Clean Light)"]
    end

    subgraph Controller_Layer ["Execution & Playback Control"]
        AnimationCtrl["AnimationController (QTimer & Snapshot Ring Buffer)"]
        RaceCtrl["RaceController (Synchronized Multi-Lane Coordinator)"]
        GrowthWorker["GrowthBenchmarkWorker (Non-Blocking QThread)"]
    end

    subgraph Core_Engine ["Algorithmic & Mathematical Core"]
        SortAlgorithms["9 Pure Algorithms (Ascending / Descending Generators)"]
        MetricsTracker["MetricsTracker (Comparisons, Swaps, Writes, Depth)"]
        DatasetGen["DatasetGenerator (Uniform, Gaussian, Reversed, etc.)"]
        DisorderEngine["DatasetAnalyzer (O(n log n) Inversions & Entropy)"]
    end

    subgraph Services_Persistence ["Services & Persistence Layer"]
        DBRepo["SQLite ExperimentRepository & Connection Manager"]
        ReportEngine["ReportService (ReportLab Vector PDF & CSV Exporter)"]
        ComparisonEngine["ComparisonService (Fair Multi-Algorithm Benchmark)"]
    end

    UI_Layer <--> Controller_Layer
    Controller_Layer <--> Core_Engine
    Controller_Layer <--> Services_Persistence
    Core_Engine --> Services_Persistence
```

### 2.1 The Two-Tier Execution Model
* **Visual Mode (Generator Pipeline)**: Algorithms yield strongly typed `SortEvent` items (`COMPARE`, `SWAP`, `OVERWRITE`, `PIVOT_SELECT`, `MARK_SORTED`). The `AnimationController` buffers snapshots in a circular history queue, allowing bidirectional playback (Play, Pause, Step Forward, and **Step Backward**).
* **Benchmark Mode (Zero-Overhead Direct Runner)**: Bypasses Qt event loops and generator yields. Algorithms run instrumented only with low-overhead integer counters and high-precision system timers, ensuring UI animation latency does not skew empirical complexity curves.

---

## 3. Core Sorting Algorithm Suite

All nine sorting algorithms natively support **Ascending (▲)** and **Descending (▼)** orders, duplicate values, and negative integers:

| # | Algorithm | Best Case | Average Case | Worst Case | Space Complexity | Stability | In-Place | Algorithm Paradigm |
|---|---|---|---|---|---|---|---|---|
| 1 | **Bubble Sort** | $O(n)$ | $O(n^2)$ | $O(n^2)$ | $O(1)$ | ✅ Stable | ✅ In-Place | Comparison / Quadratic |
| 2 | **Selection Sort** | $O(n^2)$ | $O(n^2)$ | $O(n^2)$ | $O(1)$ | ❌ Unstable | ✅ In-Place | Comparison / Selection |
| 3 | **Insertion Sort** | $O(n)$ | $O(n^2)$ | $O(n^2)$ | $O(1)$ | ✅ Stable | ✅ In-Place | Comparison / Incremental |
| 4 | **Merge Sort** | $O(n \log n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(n)$ | ✅ Stable | ❌ Auxiliary | Divide & Conquer |
| 5 | **Quick Sort** | $O(n \log n)$ | $O(n \log n)$ | $O(n^2)$ | $O(\log n)$ | ❌ Unstable | ✅ In-Place | Divide & Conquer (Partition) |
| 6 | **Heap Sort** | $O(n \log n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(1)$ | ❌ Unstable | ✅ In-Place | Binary Max/Min Heap |
| 7 | **Shell Sort** | $O(n \log n)$ | $O(n^{1.3}-n^{1.5})$ | $O(n^2)$ | $O(1)$ | ❌ Unstable | ✅ In-Place | Diminishing Increment (Knuth) |
| 8 | **Counting Sort** | $O(n + k)$ | $O(n + k)$ | $O(n + k)$ | $O(n + k)$ | ✅ Stable | ❌ Auxiliary | Non-Comparative (Integer Frequency) |
| 9 | **Radix Sort (LSD)** | $O(d \cdot (n+k))$ | $O(d \cdot (n+k))$ | $O(d \cdot (n+k))$ | $O(n + k)$ | ✅ Stable | ❌ Auxiliary | Multi-Pass Digit Bucketing |

---

## 4. Main Application Modules

1. **Dashboard**: High-level system overview, live SQLite run counters, algorithm directory cards, and quick-launch shortcuts.
2. **Sorting Playground**: Interactive visualizer with bidirectional playback (Play, Pause, Step Forward, Step Backward, Reset, Speeds 0.25x–4x), live operation counters, and custom/random input management.
3. **Algorithm Selection**: Comprehensive 8-trait catalog (time/space complexity, stability, in-place, adaptiveness) with pseudocode and single-click isolated benchmarks.
4. **Sorting Visualization**: Visualization preferences, canvas options, and strict visual state color legend.
5. **Algorithm Comparison**: Multi-algorithm benchmark executing 2 to 9 algorithms on identical dataset copies simultaneously, highlighting the fastest and most operationally efficient algorithms with PyQtGraph bar charts.
6. **Sorting Race (Grand Prix)**: Live side-by-side competition (2 to 4 lanes) stepping algorithms in synchronized lockstep with real-time rank computation and podium medals.
7. **Complexity Analyzer**: Asynchronous multi-size benchmarking across input sizes ($N = 100$ to $100,000+$) with linear and logarithmic scale growth plots, repetition statistics (mean, median, std dev), and CSV export.
8. **Dataset Analyzer**: Advanced disorder analyzer computing $O(n \log n)$ inversion counts, normalized inversion ratios, Shannon entropy (bits), and PyQtGraph distribution histograms.
9. **Learning Center**: Pedagogical encyclopedia with 12-point educational breakdowns per algorithm, step-by-step trace walkthroughs, and an interactive 10-question MCQ quiz with instant scoring and explanations.
10. **Performance Reports**: Publication-grade PDF report generator (via ReportLab) with embedded vector graphics charts and tabular CSV data export.
11. **Experiment History**: Searchable SQLite database browser storing previous runs, comparisons, and timestamps with instant replay into the Playground.
12. **Settings**: Appearance theming (Obsidian Dark vs. Pure Light), default animation delay, and database maintenance tools.

---

## 5. Visualizer Color Specification

The custom `QPainter` canvas utilizes strict color tokens to represent algorithm operations:

* **Normal Elements**: Blue (`#3b82f6`)
* **Currently Compared**: Red (`#ef4444`)
* **Swapping / Overwriting**: Amber / Yellow (`#f59e0b`)
* **Pivot Elements**: Purple (`#a855f7`)
* **Sorted Elements**: Green (`#10b981`)
* **Active Partition Window**: Sky Blue (`#0284c7`)

---

## 6. Project Directory & File Structure

```
Sorting algorithm/
├── main.py                     # Root entry point & desktop launcher
├── pyproject.toml              # Modern Python packaging configuration
├── requirements.txt            # Pinned dependency specifications
├── sortlab.spec                # PyInstaller standalone Windows EXE specification
├── pytest.ini                  # Pytest configuration file
├── README.md                   # Full system documentation
├── data/
│   └── sortlab_experiments.db  # Persistent SQLite experiment history database
├── dist/
│   └── SortLab/
│       └── SortLab.exe         # Standalone compiled Windows executable (17.4 MB)
├── sortlab/
│   ├── __init__.py
│   ├── main.py                 # Application bootstrapper & theme initialization
│   ├── assets/                 # Application icons and branding assets (.ico, .png)
│   ├── core/                   # Core algorithmic & mathematical engine
│   │   ├── algorithms/         # Manual algorithm implementations (9 algorithms)
│   │   │   ├── base.py         # BaseSortAlgorithm interface & AlgorithmMetadata
│   │   │   ├── bubble_sort.py
│   │   │   ├── selection_sort.py
│   │   │   ├── insertion_sort.py
│   │   │   ├── merge_sort.py
│   │   │   ├── quick_sort.py
│   │   │   ├── heap_sort.py
│   │   │   ├── shell_sort.py
│   │   │   ├── counting_sort.py
│   │   │   └── radix_sort.py
│   │   ├── dataset.py          # Dataset generators (Random, Gaussian, Nearly Sorted, etc.)
│   │   ├── dataset_analyzer.py # O(n log n) Inversion counter & Shannon entropy engine
│   │   ├── events.py           # SortEvent dataclasses, EventType enum & ArraySnapshot
│   │   ├── learning_data.py    # 12-point educational curriculum for all 9 algorithms
│   │   ├── quiz_data.py        # 10-question MCQ quiz curriculum & explanations
│   │   ├── registry.py         # Dynamic AlgorithmRegistry & lookup engine
│   │   └── tracker.py          # MetricsTracker for comparisons, swaps, writes & depth
│   ├── database/               # Local SQLite persistence layer
│   │   ├── connection.py       # SQLite connection manager & schema migrations
│   │   ├── models.py           # ExperimentRecord data model
│   │   └── repository.py       # ExperimentRepository CRUD operations & search
│   ├── engine/                 # Animation and race execution controllers
│   │   ├── animation_controller.py # QTimer-based step player with snapshot buffer
│   │   └── race_controller.py      # Synchronized multi-lane race coordinator
│   ├── services/               # Application business logic services
│   │   ├── benchmark_service.py    # High-resolution CPU timing & memory profiling
│   │   ├── comparison_service.py   # Fair multi-algorithm benchmark comparisons
│   │   ├── dataset_service.py      # Active dataset manager & file I/O
│   │   ├── growth_service.py       # Asynchronous QThread growth benchmark worker
│   │   └── report_service.py       # ReportLab vector PDF & CSV report compiler
│   ├── ui/                     # Presentation layer (PySide6 / Qt6)
│   │   ├── main_window.py      # Application window shell, sidebar & status bar
│   │   ├── theme/              # Obsidian Dark & Clean Light QSS palettes
│   │   ├── views/              # 12 dedicated modular views
│   │   └── widgets/            # Reusable components (Canvas, StatCard, PlaybackBar)
│   └── utils/                  # Enums, constants, validators & logging
└── tests/                      # Automated test suite (309 tests)
```

---

## 7. Installation & Quick Start

### 7.1 Prerequisites
* Python 3.10, 3.11, 3.12, 3.13, or 3.14
* Windows 10 / 11 (64-bit)

### 7.2 Setup Virtual Environment & Install Dependencies

```powershell
# 1. Open PowerShell in the project directory
cd "C:\Users\HP\OneDrive\Desktop\Sorting algorithm"

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 4. Install dependencies
pip install -r requirements.txt
```

### 7.3 Run SortLab from Source

```powershell
.\venv\Scripts\python.exe main.py
```

---

## 8. Automated Testing & Verification

SortLab includes **309 automated unit, integration, and UI tests**:

```powershell
# Run the complete test suite
.\venv\Scripts\pytest -v

# Run quick summary
.\venv\Scripts\pytest -q
```

### Verified Test Suite Breakdown:
* `tests/test_algorithms.py` (200 tests): Mathematical correctness across all 9 algorithms, Ascending & Descending orders, duplicate-heavy, and negative integer arrays.
* `tests/test_dataset.py` & `test_dataset_manager.py` (19 tests): Dataset generation, custom input parsing, shuffling, and JSON/CSV import/export.
* `tests/test_events.py` & `test_tracker.py` (9 tests): Event dispatching, operation counters, and memory tracking.
* `tests/test_validators.py` (4 tests): Formats, durations, and input boundary validation.
* `tests/test_visualization_engine.py` (14 tests): Canvas double-buffering, speed presets, and bidirectional scrubbing.
* `tests/test_performance_analyzer.py` (19 tests): High-resolution CPU timing, recursion depth, and Big-O specs.
* `tests/test_comparison_race.py` (8 tests): Fair comparisons, fastest algorithm detection, and synchronized Grand Prix racing.
* `tests/test_dataset_analyzer.py` (9 tests): $O(n \log n)$ inversion counting, Shannon entropy, and growth worker threads.
* `tests/test_learning_center.py` (15 tests): 12-point educational curriculum completeness, MCQ quiz scoring, and deep-linking.
* `tests/test_database_reports.py` (9 tests): SQLite database CRUD operations, ReportLab vector PDF reports, and CSV exports.
* `tests/test_ui_navigation.py` (3 tests): View registration, navigation stack, and theme switcher.

```
============================= 309 passed in 19.99s =============================
```

---

## 9. Windows Standalone EXE Packaging

SortLab is configured for standalone Windows compilation via **PyInstaller**:

```powershell
# Compile the Windows Standalone Executable
.\venv\Scripts\pyinstaller.exe sortlab.spec --noconfirm
```

The resulting standalone executable distribution is generated at:
```
dist/SortLab/SortLab.exe
```

Double-click `SortLab.exe` to run SortLab on any Windows PC without needing Python installed.

---

## 10. License & Academic Attribution
Developed as an educational and analytical laboratory for **Analysis of Algorithms (AOA)** coursework, laboratory assignments, and academic computer science research.

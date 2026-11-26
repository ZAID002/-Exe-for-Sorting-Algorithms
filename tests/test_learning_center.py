"""
Unit tests for SortLab Phase 8: Sorting Algorithm Learning Center.
Validates educational guides, curriculum specifications, MCQ quiz data, and LearningView UI.
"""
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from sortlab.core.learning_data import ALGORITHM_GUIDES, AlgorithmGuide
from sortlab.core.quiz_data import QUIZ_QUESTIONS, QuizQuestion
from sortlab.ui.views.learning_view import LearningView
from sortlab.ui.main_window import MainWindow


class TestLearningCurriculum:
    """Validates the completeness of all 12 educational points for each algorithm."""

    REQUIRED_ALGORITHMS = [
        "bubble_sort",
        "selection_sort",
        "insertion_sort",
        "merge_sort",
        "quick_sort",
        "heap_sort",
        "shell_sort",
        "counting_sort",
        "radix_sort",
    ]

    def test_all_algorithms_present(self):
        for algo_id in self.REQUIRED_ALGORITHMS:
            assert algo_id in ALGORITHM_GUIDES

    @pytest.mark.parametrize("algo_id", REQUIRED_ALGORITHMS)
    def test_algorithm_guide_completeness(self, algo_id):
        guide: AlgorithmGuide = ALGORITHM_GUIDES[algo_id]

        # 1. Introduction
        assert len(guide.introduction) > 20
        # 2. Working Principle
        assert len(guide.working_principle) > 20
        # 3. Step-by-Step
        assert len(guide.step_by_step) >= 3
        # 4. Pseudocode
        assert len(guide.pseudocode) > 20
        # 5. Complexities
        assert guide.best_case.startswith("O(")
        assert guide.avg_case.startswith("O(")
        assert guide.worst_case.startswith("O(")
        # 6. Space Complexity
        assert guide.space_complexity.startswith("O(")
        # 7. Advantages
        assert len(guide.advantages) >= 2
        # 8. Disadvantages
        assert len(guide.disadvantages) >= 1
        # 9. Stability
        assert isinstance(guide.is_stable, bool)
        assert len(guide.stability_explanation) > 10
        # 10. In-Place
        assert isinstance(guide.is_in_place, bool)
        assert len(guide.in_place_explanation) > 10
        # 11. Practical Applications
        assert len(guide.practical_applications) >= 2
        # 12. Example Input, Output & Trace
        assert len(guide.example_input) > 0
        assert len(guide.example_output) == len(guide.example_input)
        assert len(guide.example_trace) >= 2


class TestQuizData:
    """Validates MCQ question schema and answer bounds."""

    def test_quiz_questions_integrity(self):
        assert len(QUIZ_QUESTIONS) >= 10
        for q in QUIZ_QUESTIONS:
            assert len(q.options) == 4
            assert 0 <= q.correct_index < 4
            assert len(q.question) > 10
            assert len(q.explanation) > 10
            assert len(q.category) > 0


class TestLearningViewUI:
    """UI smoke and interaction tests for LearningView."""

    def test_learning_view_initial_and_algorithm_switching(self, qtbot):
        view = LearningView()
        qtbot.addWidget(view)

        assert view._current_algo_id == "bubble_sort"

        # Switch to Quick Sort
        view._load_algorithm("quick_sort")
        assert view._current_algo_id == "quick_sort"

        # Switch to Merge Sort
        view._load_algorithm("merge_sort")
        assert view._current_algo_id == "merge_sort"

    def test_open_in_playground_signal(self, qtbot):
        view = LearningView()
        qtbot.addWidget(view)

        view._load_algorithm("heap_sort")

        received = []
        view.navigate_requested.connect(lambda page, algo: received.append((page, algo)))

        view._open_in_playground()
        assert len(received) == 1
        assert received[0] == ("playground", "Heap Sort")

    def test_quiz_flow(self, qtbot):
        view = LearningView()
        qtbot.addWidget(view)
        view.show()

        # Switch to quiz tab
        view._switch_to_quiz_tab()
        assert view.tabs.currentIndex() == 1

        # Question 1: Worst-case Merge Sort is option 1 (O(n log n))
        q0 = QUIZ_QUESTIONS[0]
        view.radio_options[q0.correct_index].setChecked(True)
        view._submit_quiz_answer()

        assert view._quiz_score == 1
        assert view.feedback_box.isVisible() is True
        assert "Correct" in view.lbl_fb_verdict.text()

        # Next question
        view._next_question()
        assert view._quiz_index == 1

        # Reset quiz
        view._reset_quiz()
        assert view._quiz_index == 0
        assert view._quiz_score == 0

    def test_main_window_deep_link(self, qtbot):
        win = MainWindow()
        qtbot.addWidget(win)

        # Trigger deep link from learning view
        win._on_learning_navigate("playground", "Quick Sort")
        assert win.stack.currentWidget() == win._views["playground"]
        pg_view = win._views["playground"]
        assert pg_view.cmb_algorithm.currentText() == "Quick Sort"

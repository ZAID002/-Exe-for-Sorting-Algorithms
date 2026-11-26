"""
Learning Center and Pedagogical Hub for SortLab.
Provides comprehensive algorithm walkthroughs, mathematical proofs,
step-by-step trace illustrations, pseudocode viewers, and an interactive MCQ quiz module.
"""
from typing import Optional, Dict, List
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QTabWidget,
    QScrollArea,
    QRadioButton,
    QButtonGroup,
    QProgressBar,
    QMessageBox,
)

from sortlab.ui.views.base_view import BaseView
from sortlab.core.learning_data import ALGORITHM_GUIDES, AlgorithmGuide
from sortlab.core.quiz_data import QUIZ_QUESTIONS, QuizQuestion


class LearningView(BaseView):
    """
    Comprehensive Pedagogical and Educational Hub for Analysis of Algorithms.
    Includes algorithm encyclopedia with 12-point breakdowns and an interactive MCQ quiz.
    """
    navigate_requested = Signal(str, str)  # (page_key, algorithm_name)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(
            title="Learning Center & Algorithm Encyclopedia",
            subtitle="Master algorithm mechanics, asymptotic complexities, mathematical proofs, and test your knowledge.",
            action_text="Take AOA Quiz 🧠",
            parent=parent
        )
        self.header.action_clicked.connect(self._switch_to_quiz_tab)

        self._current_algo_id = "bubble_sort"
        self._quiz_index = 0
        self._quiz_score = 0
        self._quiz_answers: Dict[int, int] = {}
        self._quiz_submitted: Dict[int, bool] = {}

        self._build_ui()
        self._load_algorithm("bubble_sort")

    def _build_ui(self) -> None:
        # Main Tab Widget
        self.tabs = QTabWidget(self)
        self.tabs.setStyleSheet(
            "QTabWidget::pane { border: 1px solid #1e293b; background: transparent; border-radius: 8px; } "
            "QTabBar::tab { background: #0f172a; color: #94a3b8; padding: 10px 20px; font-weight: 600; font-size: 13px; border-top-left-radius: 6px; border-top-right-radius: 6px; } "
            "QTabBar::tab:selected { background: #1e293b; color: #38bdf8; border-bottom: 2px solid #38bdf8; }"
        )

        # Tab 1: Encyclopedia
        self.tab_encyclopedia = QWidget()
        self._build_encyclopedia_tab(self.tab_encyclopedia)
        self.tabs.addTab(self.tab_encyclopedia, "📚  Algorithm Encyclopedia")

        # Tab 2: MCQ Quiz
        self.tab_quiz = QWidget()
        self._build_quiz_tab(self.tab_quiz)
        self.tabs.addTab(self.tab_quiz, "🧠  Interactive AOA Quiz")

        self.content_layout.addWidget(self.tabs)

    # =========================================================================
    # TAB 1: ALGORITHM ENCYCLOPEDIA
    # =========================================================================

    def _build_encyclopedia_tab(self, container: QWidget) -> None:
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(12)

        # Horizontal Algorithm Selector Bar
        sel_card = QFrame()
        sel_card.setProperty("class", "card")
        s_layout = QHBoxLayout(sel_card)
        s_layout.setContentsMargins(12, 8, 12, 8)
        s_layout.setSpacing(8)

        lbl_pick = QLabel("SELECT TOPIC:")
        lbl_pick.setProperty("class", "stat-label")
        s_layout.addWidget(lbl_pick)

        self._algo_buttons: Dict[str, QPushButton] = {}
        for algo_id, guide in ALGORITHM_GUIDES.items():
            btn = QPushButton(guide.name)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet("font-size: 12px; font-weight: 600; padding: 6px 12px;")
            btn.clicked.connect(lambda checked=False, aid=algo_id: self._load_algorithm(aid))
            self._algo_buttons[algo_id] = btn
            s_layout.addWidget(btn)

        s_layout.addStretch()
        layout.addWidget(sel_card)

        # Scroll Area for Encyclopedia Content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        self.encyclopedia_content = QWidget()
        self.encyclopedia_layout = QVBoxLayout(self.encyclopedia_content)
        self.encyclopedia_layout.setContentsMargins(0, 0, 0, 0)
        self.encyclopedia_layout.setSpacing(14)

        scroll.setWidget(self.encyclopedia_content)
        layout.addWidget(scroll)

    def _load_algorithm(self, algo_id: str) -> None:
        """Loads and renders all 12 curriculum points for the chosen algorithm."""
        self._current_algo_id = algo_id
        guide: AlgorithmGuide = ALGORITHM_GUIDES[algo_id]

        # Highlight active button
        for aid, btn in self._algo_buttons.items():
            if aid == algo_id:
                btn.setProperty("class", "btn-primary")
            else:
                btn.setProperty("class", "")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        # Clear existing content
        while self.encyclopedia_layout.count() > 0:
            child = self.encyclopedia_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        # 1. Header Banner Card with Playground Link Button
        banner = QFrame()
        banner.setProperty("class", "card")
        banner.setStyleSheet(
            "background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e293b, stop:1 #0f172a); "
            "border: 1px solid #3b82f6; border-radius: 10px; padding: 14px 18px;"
        )
        b_layout = QHBoxLayout(banner)
        b_layout.setContentsMargins(10, 8, 10, 8)

        v_head = QVBoxLayout()
        v_head.setSpacing(4)
        lbl_title = QLabel(guide.name)
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 800; color: #f8fafc;")
        lbl_tagline = QLabel(guide.tagline)
        lbl_tagline.setStyleSheet("font-size: 13px; color: #94a3b8; font-style: italic;")
        v_head.addWidget(lbl_title)
        v_head.addWidget(lbl_tagline)

        # Trait badges
        h_badges = QHBoxLayout()
        h_badges.setSpacing(8)
        badge_stable = QLabel("Stable" if guide.is_stable else "Unstable")
        badge_stable.setStyleSheet(
            "background: #10b98122; color: #10b981; font-weight: 700; padding: 2px 8px; border-radius: 4px;"
            if guide.is_stable else
            "background: #f59e0b22; color: #f59e0b; font-weight: 700; padding: 2px 8px; border-radius: 4px;"
        )
        badge_inplace = QLabel("In-Place (O(1))" if guide.is_in_place else "Auxiliary Memory Required")
        badge_inplace.setStyleSheet("background: #3b82f622; color: #3b82f6; font-weight: 700; padding: 2px 8px; border-radius: 4px;")
        h_badges.addWidget(badge_stable)
        h_badges.addWidget(badge_inplace)
        h_badges.addStretch()
        v_head.addLayout(h_badges)

        b_layout.addLayout(v_head)
        b_layout.addStretch()

        # Learn More & Visualize in Playground Button
        btn_playground = QPushButton("Visualize in Playground 🚀")
        btn_playground.setProperty("class", "btn-primary")
        btn_playground.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_playground.setStyleSheet("font-size: 13px; font-weight: 700; padding: 10px 18px;")
        btn_playground.clicked.connect(self._open_in_playground)
        b_layout.addWidget(btn_playground)

        self.encyclopedia_layout.addWidget(banner)

        # 2. Introduction & Working Principle
        intro_card = QFrame()
        intro_card.setProperty("class", "card")
        i_layout = QVBoxLayout(intro_card)
        i_layout.setContentsMargins(16, 14, 16, 14)
        i_layout.setSpacing(10)

        lbl_i_head = QLabel("1. INTRODUCTION & OVERVIEW")
        lbl_i_head.setProperty("class", "section-title")
        lbl_intro_p = QLabel(guide.introduction)
        lbl_intro_p.setWordWrap(True)
        lbl_intro_p.setStyleSheet("font-size: 13px; color: #cbd5e1; line-height: 1.5;")

        lbl_w_head = QLabel("2. WORKING PRINCIPLE")
        lbl_w_head.setProperty("class", "section-title")
        lbl_work_p = QLabel(guide.working_principle)
        lbl_work_p.setWordWrap(True)
        lbl_work_p.setStyleSheet("font-size: 13px; color: #cbd5e1; line-height: 1.5;")

        i_layout.addWidget(lbl_i_head)
        i_layout.addWidget(lbl_intro_p)
        i_layout.addSpacing(6)
        i_layout.addWidget(lbl_w_head)
        i_layout.addWidget(lbl_work_p)
        self.encyclopedia_layout.addWidget(intro_card)

        # 3. Step-by-Step Walkthrough
        steps_card = QFrame()
        steps_card.setProperty("class", "card")
        st_layout = QVBoxLayout(steps_card)
        st_layout.setContentsMargins(16, 14, 16, 14)
        st_layout.setSpacing(8)

        lbl_st_head = QLabel("3. STEP-BY-STEP EXECUTION WALKTHROUGH")
        lbl_st_head.setProperty("class", "section-title")
        st_layout.addWidget(lbl_st_head)

        for step_text in guide.step_by_step:
            s_box = QFrame()
            s_box.setStyleSheet("background: #0f172a; border-left: 3px solid #38bdf8; border-radius: 4px; padding: 8px 12px;")
            sb_layout = QHBoxLayout(s_box)
            sb_layout.setContentsMargins(6, 4, 6, 4)
            lbl_step = QLabel(step_text)
            lbl_step.setWordWrap(True)
            lbl_step.setStyleSheet("font-size: 12px; color: #f1f5f9;")
            sb_layout.addWidget(lbl_step)
            st_layout.addWidget(s_box)

        self.encyclopedia_layout.addWidget(steps_card)

        # 4. Example Input, Output & Trace Box
        ex_card = QFrame()
        ex_card.setProperty("class", "card")
        e_layout = QVBoxLayout(ex_card)
        e_layout.setContentsMargins(16, 14, 16, 14)
        e_layout.setSpacing(10)

        lbl_e_head = QLabel("4. CONCRETE TRACE & EXECUTION EXAMPLE")
        lbl_e_head.setProperty("class", "section-title")
        e_layout.addWidget(lbl_e_head)

        h_io = QHBoxLayout()
        h_io.setSpacing(20)

        in_box = QFrame()
        in_box.setStyleSheet("background: #0f172a; border: 1px solid #334155; border-radius: 6px; padding: 8px;")
        v_in = QVBoxLayout(in_box)
        lbl_in_t = QLabel("EXAMPLE INPUT:")
        lbl_in_t.setProperty("class", "stat-label")
        lbl_in_val = QLabel(str(list(guide.example_input)))
        lbl_in_val.setStyleSheet("font-size: 14px; font-weight: 700; color: #f59e0b; font-family: Consolas, monospace;")
        v_in.addWidget(lbl_in_t)
        v_in.addWidget(lbl_in_val)
        h_io.addWidget(in_box)

        out_box = QFrame()
        out_box.setStyleSheet("background: #0f172a; border: 1px solid #334155; border-radius: 6px; padding: 8px;")
        v_out = QVBoxLayout(out_box)
        lbl_out_t = QLabel("SORTED OUTPUT:")
        lbl_out_t.setProperty("class", "stat-label")
        lbl_out_val = QLabel(str(list(guide.example_output)))
        lbl_out_val.setStyleSheet("font-size: 14px; font-weight: 700; color: #10b981; font-family: Consolas, monospace;")
        v_out.addWidget(lbl_out_t)
        v_out.addWidget(lbl_out_val)
        h_io.addWidget(out_box)

        e_layout.addLayout(h_io)

        # Trace Log Box
        lbl_tr_head = QLabel("Step-by-Step Trace:")
        lbl_tr_head.setStyleSheet("font-size: 12px; font-weight: 600; color: #94a3b8; margin-top: 4px;")
        e_layout.addWidget(lbl_tr_head)

        trace_frame = QFrame()
        trace_frame.setStyleSheet("background: #090d16; border: 1px solid #1e293b; border-radius: 6px; padding: 10px;")
        v_tr = QVBoxLayout(trace_frame)
        v_tr.setSpacing(4)
        for t_line in guide.example_trace:
            lbl_tl = QLabel(t_line)
            lbl_tl.setStyleSheet("font-family: Consolas, monospace; font-size: 12px; color: #94a3b8;")
            v_tr.addWidget(lbl_tl)
        e_layout.addWidget(trace_frame)

        self.encyclopedia_layout.addWidget(ex_card)

        # 5. Complexity & Memory Matrix
        comp_card = QFrame()
        comp_card.setProperty("class", "card")
        c_layout = QVBoxLayout(comp_card)
        c_layout.setContentsMargins(16, 14, 16, 14)
        c_layout.setSpacing(10)

        lbl_c_head = QLabel("5. ASYMPTOTIC COMPLEXITY & MEMORY MATRIX")
        lbl_c_head.setProperty("class", "section-title")
        c_layout.addWidget(lbl_c_head)

        c_grid = QGridLayout()
        c_grid.setSpacing(10)

        b_best = self._build_stat_tile("BEST CASE", guide.best_case, "#10b981")
        b_avg = self._build_stat_tile("AVERAGE CASE", guide.avg_case, "#38bdf8")
        b_worst = self._build_stat_tile("WORST CASE", guide.worst_case, "#ef4444")
        b_space = self._build_stat_tile("SPACE COMPLEXITY", guide.space_complexity, "#a855f7")

        c_grid.addWidget(b_best, 0, 0)
        c_grid.addWidget(b_avg, 0, 1)
        c_grid.addWidget(b_worst, 0, 2)
        c_grid.addWidget(b_space, 0, 3)
        c_layout.addLayout(c_grid)

        lbl_cx = QLabel(guide.complexity_explanation)
        lbl_cx.setWordWrap(True)
        lbl_cx.setStyleSheet("font-size: 12px; color: #94a3b8; line-height: 1.4; margin-top: 4px;")
        c_layout.addWidget(lbl_cx)

        # Stability and In-place notes
        v_notes = QVBoxLayout()
        v_notes.setSpacing(4)
        lbl_st_note = QLabel(f"• Stability: {guide.stability_explanation}")
        lbl_st_note.setWordWrap(True)
        lbl_st_note.setStyleSheet("font-size: 12px; color: #cbd5e1;")
        lbl_ip_note = QLabel(f"• In-Place Property: {guide.in_place_explanation}")
        lbl_ip_note.setWordWrap(True)
        lbl_ip_note.setStyleSheet("font-size: 12px; color: #cbd5e1;")
        v_notes.addWidget(lbl_st_note)
        v_notes.addWidget(lbl_ip_note)
        c_layout.addLayout(v_notes)

        self.encyclopedia_layout.addWidget(comp_card)

        # 6. Pseudocode Block
        code_card = QFrame()
        code_card.setProperty("class", "card")
        cd_layout = QVBoxLayout(code_card)
        cd_layout.setContentsMargins(16, 14, 16, 14)
        cd_layout.setSpacing(8)

        lbl_cd_head = QLabel("6. FORMAL PSEUDOCODE")
        lbl_cd_head.setProperty("class", "section-title")
        cd_layout.addWidget(lbl_cd_head)

        code_box = QFrame()
        code_box.setStyleSheet("background: #090d16; border: 1px solid #1e293b; border-radius: 6px; padding: 12px;")
        cb_layout = QVBoxLayout(code_box)
        lbl_code = QLabel(guide.pseudocode)
        lbl_code.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        lbl_code.setStyleSheet("font-family: Consolas, 'Courier New', monospace; font-size: 12px; color: #38bdf8; line-height: 1.4;")
        cb_layout.addWidget(lbl_code)
        cd_layout.addWidget(code_box)

        self.encyclopedia_layout.addWidget(code_card)

        # 7. Advantages & Disadvantages Row
        pros_cons_frame = QFrame()
        pc_layout = QHBoxLayout(pros_cons_frame)
        pc_layout.setContentsMargins(0, 0, 0, 0)
        pc_layout.setSpacing(14)

        # Advantages Card (Green)
        card_pro = QFrame()
        card_pro.setProperty("class", "card")
        card_pro.setStyleSheet("border-left: 3px solid #10b981;")
        cp_layout = QVBoxLayout(card_pro)
        cp_layout.setContentsMargins(14, 12, 14, 12)
        cp_layout.setSpacing(6)
        lbl_pro_t = QLabel("7. ADVANTAGES & STRENGTHS")
        lbl_pro_t.setStyleSheet("font-size: 13px; font-weight: 700; color: #10b981;")
        cp_layout.addWidget(lbl_pro_t)
        for adv in guide.advantages:
            l_adv = QLabel(f"✔  {adv}")
            l_adv.setWordWrap(True)
            l_adv.setStyleSheet("font-size: 12px; color: #cbd5e1;")
            cp_layout.addWidget(l_adv)
        pc_layout.addWidget(card_pro)

        # Disadvantages Card (Red)
        card_con = QFrame()
        card_con.setProperty("class", "card")
        card_con.setStyleSheet("border-left: 3px solid #ef4444;")
        cc_layout = QVBoxLayout(card_con)
        cc_layout.setContentsMargins(14, 12, 14, 12)
        cc_layout.setSpacing(6)
        lbl_con_t = QLabel("8. DISADVANTAGES & LIMITATIONS")
        lbl_con_t.setStyleSheet("font-size: 13px; font-weight: 700; color: #ef4444;")
        cc_layout.addWidget(lbl_con_t)
        for dis in guide.disadvantages:
            l_dis = QLabel(f"✖  {dis}")
            l_dis.setWordWrap(True)
            l_dis.setStyleSheet("font-size: 12px; color: #cbd5e1;")
            cc_layout.addWidget(l_dis)
        pc_layout.addWidget(card_con)

        self.encyclopedia_layout.addWidget(pros_cons_frame)

        # 8. Practical Real-World Applications
        app_card = QFrame()
        app_card.setProperty("class", "card")
        ap_layout = QVBoxLayout(app_card)
        ap_layout.setContentsMargins(16, 14, 16, 14)
        ap_layout.setSpacing(8)

        lbl_ap_head = QLabel("9. PRACTICAL APPLICATIONS & REAL-WORLD USE CASES")
        lbl_ap_head.setProperty("class", "section-title")
        ap_layout.addWidget(lbl_ap_head)

        for app_text in guide.practical_applications:
            l_app = QLabel(f"🚀  {app_text}")
            l_app.setWordWrap(True)
            l_app.setStyleSheet("font-size: 12px; color: #e2e8f0;")
            ap_layout.addWidget(l_app)

        self.encyclopedia_layout.addWidget(app_card)

    def _build_stat_tile(self, label: str, value: str, color_hex: str) -> QFrame:
        f = QFrame()
        f.setStyleSheet(f"background: #0f172a; border: 1px solid #1e293b; border-radius: 6px; padding: 10px;")
        l = QVBoxLayout(f)
        l.setContentsMargins(6, 4, 6, 4)
        l.setSpacing(2)
        lbl_l = QLabel(label)
        lbl_l.setProperty("class", "stat-label")
        lbl_v = QLabel(value)
        lbl_v.setStyleSheet(f"font-size: 18px; font-weight: 800; color: {color_hex};")
        l.addWidget(lbl_l)
        l.addWidget(lbl_v)
        return f

    def _open_in_playground(self) -> None:
        """Emits signal to switch to playground with active algorithm."""
        guide = ALGORITHM_GUIDES[self._current_algo_id]
        self.navigate_requested.emit("playground", guide.name)

    def _switch_to_quiz_tab(self) -> None:
        self.tabs.setCurrentIndex(1)

    # =========================================================================
    # TAB 2: INTERACTIVE AOA MCQ QUIZ
    # =========================================================================

    def _build_quiz_tab(self, container: QWidget) -> None:
        layout = QVBoxLayout(container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        # Header Progress Card
        head_card = QFrame()
        head_card.setProperty("class", "card")
        h_layout = QVBoxLayout(head_card)
        h_layout.setContentsMargins(14, 10, 14, 10)
        h_layout.setSpacing(6)

        h_top = QHBoxLayout()
        self.lbl_quiz_counter = QLabel("QUESTION 1 OF 10")
        self.lbl_quiz_counter.setProperty("class", "stat-label")
        h_top.addWidget(self.lbl_quiz_counter)
        h_top.addStretch()

        self.lbl_quiz_category = QLabel("Category: Time Complexity")
        self.lbl_quiz_category.setStyleSheet("font-size: 12px; color: #38bdf8; font-weight: 600;")
        h_top.addWidget(self.lbl_quiz_category)

        self.lbl_quiz_score = QLabel("Score: 0 / 0 (0%)")
        self.lbl_quiz_score.setStyleSheet("font-size: 12px; color: #10b981; font-weight: 700; margin-left: 14px;")
        h_top.addWidget(self.lbl_quiz_score)

        h_layout.addLayout(h_top)

        self.quiz_progress_bar = QProgressBar()
        self.quiz_progress_bar.setRange(0, len(QUIZ_QUESTIONS))
        self.quiz_progress_bar.setValue(1)
        self.quiz_progress_bar.setFixedHeight(8)
        h_layout.addWidget(self.quiz_progress_bar)

        layout.addWidget(head_card)

        # Question & Options Card
        self.q_card = QFrame()
        self.q_card.setProperty("class", "card")
        q_layout = QVBoxLayout(self.q_card)
        q_layout.setContentsMargins(18, 16, 18, 16)
        q_layout.setSpacing(14)

        self.lbl_question_text = QLabel("Question text will appear here.")
        self.lbl_question_text.setWordWrap(True)
        self.lbl_question_text.setStyleSheet("font-size: 16px; font-weight: 700; color: #f8fafc;")
        q_layout.addWidget(self.lbl_question_text)

        # 4 Radio Button Options
        self.option_group = QButtonGroup(self)
        self.radio_options: List[QRadioButton] = []

        for i in range(4):
            rb = QRadioButton(f"Option {i + 1}")
            rb.setStyleSheet(
                "QRadioButton { font-size: 13px; color: #cbd5e1; padding: 6px 10px; spacing: 8px; } "
                "QRadioButton::indicator { width: 16px; height: 16px; } "
                "QRadioButton:hover { color: #38bdf8; }"
            )
            self.option_group.addButton(rb, i)
            self.radio_options.append(rb)
            q_layout.addWidget(rb)

        # Submit & Feedback Area
        h_submit = QHBoxLayout()
        self.btn_submit_answer = QPushButton("Submit Answer ✔️")
        self.btn_submit_answer.setProperty("class", "btn-primary")
        self.btn_submit_answer.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_submit_answer.clicked.connect(self._submit_quiz_answer)
        h_submit.addWidget(self.btn_submit_answer)
        h_submit.addStretch()
        q_layout.addLayout(h_submit)

        # Feedback box
        self.feedback_box = QFrame()
        self.feedback_box.setVisible(False)
        self.fb_layout = QVBoxLayout(self.feedback_box)
        self.fb_layout.setContentsMargins(12, 10, 12, 10)
        self.fb_layout.setSpacing(4)

        self.lbl_fb_verdict = QLabel("Verdict")
        self.lbl_fb_verdict.setStyleSheet("font-size: 14px; font-weight: 800;")
        self.lbl_fb_exp = QLabel("Detailed explanation goes here.")
        self.lbl_fb_exp.setWordWrap(True)
        self.lbl_fb_exp.setStyleSheet("font-size: 12px; color: #cbd5e1; line-height: 1.4;")

        self.fb_layout.addWidget(self.lbl_fb_verdict)
        self.fb_layout.addWidget(self.lbl_fb_exp)
        q_layout.addWidget(self.feedback_box)

        layout.addWidget(self.q_card)

        # Footer Navigation Row
        nav_row = QHBoxLayout()
        nav_row.setSpacing(10)

        self.btn_prev_q = QPushButton("⬅️  Previous Question")
        self.btn_prev_q.clicked.connect(self._prev_question)
        nav_row.addWidget(self.btn_prev_q)

        self.btn_next_q = QPushButton("Next Question  ➡️")
        self.btn_next_q.clicked.connect(self._next_question)
        nav_row.addWidget(self.btn_next_q)

        nav_row.addStretch()

        self.btn_reset_quiz = QPushButton("🔄  Reset Quiz")
        self.btn_reset_quiz.clicked.connect(self._reset_quiz)
        nav_row.addWidget(self.btn_reset_quiz)

        layout.addLayout(nav_row)
        layout.addStretch()

        # Load first question
        self._load_quiz_question(0)

    def _load_quiz_question(self, index: int) -> None:
        """Displays question at the specified index."""
        self._quiz_index = index
        q = QUIZ_QUESTIONS[index]

        total = len(QUIZ_QUESTIONS)
        self.lbl_quiz_counter.setText(f"QUESTION {index + 1} OF {total}")
        self.lbl_quiz_category.setText(f"Category: {q.category}")
        self.quiz_progress_bar.setValue(index + 1)

        self.lbl_question_text.setText(f"{index + 1}.  {q.question}")

        self.option_group.setExclusive(False)
        for i, opt_text in enumerate(q.options):
            rb = self.radio_options[i]
            rb.setText(opt_text)
            rb.setChecked(self._quiz_answers.get(index) == i)
            rb.setEnabled(index not in self._quiz_submitted)
        self.option_group.setExclusive(True)

        self.btn_prev_q.setEnabled(index > 0)
        self.btn_next_q.setEnabled(index < total - 1)

        # Show existing feedback if already submitted
        if index in self._quiz_submitted:
            self.btn_submit_answer.setEnabled(False)
            self._display_feedback(index)
        else:
            self.btn_submit_answer.setEnabled(True)
            self.feedback_box.setVisible(False)

    def _submit_quiz_answer(self) -> None:
        """Scores and validates the selected option for the current question."""
        selected_id = self.option_group.checkedId()
        if selected_id < 0:
            QMessageBox.warning(self, "Select an Answer", "Please choose an answer before submitting.")
            return

        self._quiz_answers[self._quiz_index] = selected_id
        self._quiz_submitted[self._quiz_index] = True

        q = QUIZ_QUESTIONS[self._quiz_index]
        if selected_id == q.correct_index:
            self._quiz_score += 1

        total_answered = len(self._quiz_submitted)
        pct = (self._quiz_score / total_answered) * 100.0 if total_answered > 0 else 0.0
        self.lbl_quiz_score.setText(f"Score: {self._quiz_score} / {total_answered} ({pct:.0f}%)")

        self.btn_submit_answer.setEnabled(False)
        for rb in self.radio_options:
            rb.setEnabled(False)

        self._display_feedback(self._quiz_index)

        # Check if quiz is fully complete
        if total_answered == len(QUIZ_QUESTIONS):
            self._show_quiz_summary()

    def _display_feedback(self, index: int) -> None:
        q = QUIZ_QUESTIONS[index]
        user_choice = self._quiz_answers.get(index, -1)
        is_correct = (user_choice == q.correct_index)

        if is_correct:
            self.feedback_box.setStyleSheet(
                "background: #064e3b; border: 1px solid #10b981; border-radius: 6px; padding: 10px;"
            )
            self.lbl_fb_verdict.setText("✔  Correct! Outstanding!")
            self.lbl_fb_verdict.setStyleSheet("font-size: 14px; font-weight: 800; color: #34d399;")
        else:
            self.feedback_box.setStyleSheet(
                "background: #450a0a; border: 1px solid #ef4444; border-radius: 6px; padding: 10px;"
            )
            correct_text = q.options[q.correct_index]
            self.lbl_fb_verdict.setText(f"✖  Incorrect. Correct Answer: {correct_text}")
            self.lbl_fb_verdict.setStyleSheet("font-size: 14px; font-weight: 800; color: #f87171;")

        self.lbl_fb_exp.setText(q.explanation)
        self.feedback_box.setVisible(True)

    def _prev_question(self) -> None:
        if self._quiz_index > 0:
            self._load_quiz_question(self._quiz_index - 1)

    def _next_question(self) -> None:
        if self._quiz_index < len(QUIZ_QUESTIONS) - 1:
            self._load_quiz_question(self._quiz_index + 1)

    def _reset_quiz(self) -> None:
        self._quiz_score = 0
        self._quiz_answers.clear()
        self._quiz_submitted.clear()
        self.lbl_quiz_score.setText("Score: 0 / 0 (0%)")
        self._load_quiz_question(0)

    def _show_quiz_summary(self) -> None:
        total = len(QUIZ_QUESTIONS)
        pct = (self._quiz_score / total) * 100.0

        if pct >= 90:
            title = "🏆 AOA Grand Master!"
            msg = f"Incredible score! You achieved {self._quiz_score}/{total} ({pct:.0f}%).\nYou have mastered sorting algorithm complexity and mechanics."
        elif pct >= 70:
            title = "🥈 AOA Scholar!"
            msg = f"Great work! You scored {self._quiz_score}/{total} ({pct:.0f}%).\nYou have a strong grasp of sorting principles."
        else:
            title = "📚 Keep Studying!"
            msg = f"You scored {self._quiz_score}/{total} ({pct:.0f}%).\nReview the Algorithm Encyclopedia tab to master these concepts."

        QMessageBox.information(self, title, msg)

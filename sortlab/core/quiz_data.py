"""
MCQ Quiz curriculum for SortLab Learning Center.
Tests algorithm complexity, stability, in-place behavior, and asymptotic invariants.
"""
from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class QuizQuestion:
    """Represents a multiple-choice question in the AOA quiz."""
    id: int
    question: str
    options: Tuple[str, ...]
    correct_index: int
    explanation: str
    category: str


QUIZ_QUESTIONS: List[QuizQuestion] = [
    QuizQuestion(
        id=1,
        question="What is the worst-case time complexity of Merge Sort?",
        options=("O(n)", "O(n log n)", "O(n²)", "O(log n)"),
        correct_index=1,
        explanation="Merge Sort always divides the array into two halves (depth log n) and performs linear merging at each level, guaranteeing O(n log n) even in the worst case.",
        category="Time Complexity"
    ),
    QuizQuestion(
        id=2,
        question="Which of the following sorting algorithms is UNSTABLE by default?",
        options=("Bubble Sort", "Insertion Sort", "Merge Sort", "Quick Sort"),
        correct_index=3,
        explanation="Quick Sort partitions elements by swapping them across long distances around the pivot, which can reorder identical elements, making it unstable.",
        category="Stability"
    ),
    QuizQuestion(
        id=3,
        question="What is the mathematical lower bound for ANY comparison-based sorting algorithm in the worst case?",
        options=("Ω(n)", "Ω(n log n)", "Ω(n²)", "Ω(1)"),
        correct_index=1,
        explanation="By decision tree analysis, distinguishing between n! permutations requires a binary tree of height at least log2(n!) ≈ n log2(n) - n log2(e) = Ω(n log n).",
        category="Asymptotic Theory"
    ),
    QuizQuestion(
        id=4,
        question="Which algorithm achieves O(n) best-case linear runtime on an already sorted array?",
        options=("Selection Sort", "Insertion Sort", "Heap Sort", "Merge Sort"),
        correct_index=1,
        explanation="Insertion Sort scans backward; if the array is already sorted, the while-loop condition fails on the very first comparison, requiring only (n - 1) operations.",
        category="Adaptivity"
    ),
    QuizQuestion(
        id=5,
        question="What is the auxiliary space complexity of Heap Sort?",
        options=("O(1)", "O(log n)", "O(n)", "O(n log n)"),
        correct_index=0,
        explanation="Heap Sort constructs and extracts the binary heap directly within the existing input array indices without allocating secondary arrays, requiring O(1) auxiliary space.",
        category="Space Complexity"
    ),
    QuizQuestion(
        id=6,
        question="Why can Counting Sort sort in O(n + k) linear time, defeating the Ω(n log n) barrier?",
        options=(
            "It uses advanced multi-threading.",
            "It is not a comparison-based sort and counts element frequencies directly.",
            "It only sorts arrays of size N < 100.",
            "It uses logarithmic hash tables."
        ),
        correct_index=1,
        explanation="The Ω(n log n) lower bound strictly applies to comparison-based sorts. Counting Sort relies on integer arithmetic and array indexing rather than pairwise comparisons.",
        category="Algorithm Paradigms"
    ),
    QuizQuestion(
        id=7,
        question="What happens to standard Quick Sort's performance when the array is already sorted and the last element is chosen as the pivot?",
        options=(
            "It runs in optimal O(n) time.",
            "It runs in O(n log n) time.",
            "It degrades to quadratic O(n²) time.",
            "It crashes with division by zero."
        ),
        correct_index=2,
        explanation="If the array is sorted and the pivot is the extreme element, partition sizes become n-1 and 0, resulting in n recursive levels and O(n²) worst-case runtime.",
        category="Worst-Case Analysis"
    ),
    QuizQuestion(
        id=8,
        question="Which sorting algorithm performs the minimum number of array writes (swaps), at most (n - 1)?",
        options=("Bubble Sort", "Selection Sort", "Quick Sort", "Insertion Sort"),
        correct_index=1,
        explanation="Selection Sort scans to find the absolute minimum and performs exactly one swap per outer loop pass, totaling at most (n - 1) swaps. This makes it ideal for flash memory.",
        category="Memory Efficiency"
    ),
    QuizQuestion(
        id=9,
        question="In Radix Sort (LSD), what does 'LSD' stand for?",
        options=(
            "Linear Step Divider",
            "Lowest Scaled Data",
            "Least Significant Digit",
            "List Storage Decomposition"
        ),
        correct_index=2,
        explanation="LSD stands for Least Significant Digit. It sorts numbers starting from the 1s place up to the highest-order digit using a stable sub-sort.",
        category="Terminology"
    ),
    QuizQuestion(
        id=10,
        question="What makes an algorithm 'in-place'?",
        options=(
            "It sorts elements without user interaction.",
            "It uses at most O(1) or O(log n) auxiliary memory outside the input array.",
            "It only runs on desktop operating systems.",
            "It preserves the order of duplicate items."
        ),
        correct_index=1,
        explanation="An in-place algorithm mutates input data directly, using O(1) scalar memory or at most O(log n) call stack frames, without allocating O(n) secondary arrays.",
        category="Definitions"
    )
]

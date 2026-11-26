"""
Educational Encyclopedia and Curriculum Data for SortLab Learning Center.
Contains comprehensive, beginner-friendly explanations, mechanics, pseudocode,
complexities, advantages/disadvantages, real-world applications, and trace examples
for all 9 sorting algorithms.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class AlgorithmGuide:
    """Comprehensive educational curriculum for a single sorting algorithm."""
    id: str
    name: str
    tagline: str
    introduction: str
    working_principle: str
    step_by_step: Tuple[str, ...]
    pseudocode: str
    best_case: str
    avg_case: str
    worst_case: str
    space_complexity: str
    complexity_explanation: str
    is_stable: bool
    stability_explanation: str
    is_in_place: bool
    in_place_explanation: str
    advantages: Tuple[str, ...]
    disadvantages: Tuple[str, ...]
    practical_applications: Tuple[str, ...]
    example_input: Tuple[int, ...]
    example_output: Tuple[int, ...]
    example_trace: Tuple[str, ...]


ALGORITHM_GUIDES: Dict[str, AlgorithmGuide] = {
    "bubble_sort": AlgorithmGuide(
        id="bubble_sort",
        name="Bubble Sort",
        tagline="Simple comparison sort that repeatedly bubbles the largest element to the end.",
        introduction=(
            "Bubble Sort is one of the simplest sorting algorithms taught in computer science. "
            "It gets its name from the way smaller or larger elements 'bubble' to the top (or end) "
            "of the list through consecutive adjacent swaps, much like air bubbles rising in water."
        ),
        working_principle=(
            "Iterate through the array multiple times. In each pass, compare adjacent pairs of elements. "
            "If an element is greater than its right neighbor, swap them. At the end of the first pass, "
            "the largest element is guaranteed to be in its correct final position at the end. Repeat for the rest."
        ),
        step_by_step=(
            "1. Start at the first element (index 0).",
            "2. Compare the current element with the adjacent element to its right.",
            "3. If current > neighbor, swap them; otherwise, leave them alone.",
            "4. Move to the next index and repeat step 2 until the end of the unsorted segment.",
            "5. After each pass, the rightmost unsorted position becomes permanently sorted.",
            "6. Optimization: If a complete pass finishes with zero swaps, the array is already sorted—terminate early."
        ),
        pseudocode=(
            "procedure BubbleSort(A : list of sortable items)\n"
            "    n := length(A)\n"
            "    repeat\n"
            "        swapped := false\n"
            "        for i := 1 to n - 1 inclusive do\n"
            "            if A[i-1] > A[i] then\n"
            "                swap(A[i-1], A[i])\n"
            "                swapped := true\n"
            "            end if\n"
            "        end for\n"
            "        n := n - 1\n"
            "    until not swapped\n"
            "end procedure"
        ),
        best_case="O(n)",
        avg_case="O(n²)",
        worst_case="O(n²)",
        space_complexity="O(1)",
        complexity_explanation=(
            "• Best Case O(n): When input is already sorted, early termination detects zero swaps on the first pass.\n"
            "• Worst Case O(n²): When input is reverse-sorted, requires n(n-1)/2 comparisons and swaps.\n"
            "• Average Case O(n²): For random arrays, on average requires n(n-1)/4 comparisons and swaps."
        ),
        is_stable=True,
        stability_explanation="Stable: Adjacent elements are only swapped when strictly greater (A[i-1] > A[i]), so equal elements preserve their original relative order.",
        is_in_place=True,
        in_place_explanation="In-Place: Reorders elements directly within the existing array using only O(1) auxiliary variables for swapping.",
        advantages=(
            "Extremely easy to understand, implement, and debug.",
            "Detects sorted arrays in linear O(n) time with early termination flag.",
            "Requires no auxiliary memory (in-place O(1)).",
            "Stable sorting algorithm."
        ),
        disadvantages=(
            "Quadratic O(n²) average and worst-case time makes it unusable on large datasets.",
            "Excessive number of memory writes/swaps compared to Selection Sort or Insertion Sort."
        ),
        practical_applications=(
            "Introductory pedagogy and educational computer science curricula.",
            "Detecting if a dataset is already almost sorted with tiny N.",
            "Graphics hardware where simple branchless swap networks are implemented in silicon."
        ),
        example_input=(5, 1, 4, 2, 8),
        example_output=(1, 2, 4, 5, 8),
        example_trace=(
            "Initial Array: [5, 1, 4, 2, 8]",
            "Pass 1: Compare (5, 1) -> Swap -> [1, 5, 4, 2, 8]",
            "Pass 1: Compare (5, 4) -> Swap -> [1, 4, 5, 2, 8]",
            "Pass 1: Compare (5, 2) -> Swap -> [1, 4, 2, 5, 8]",
            "Pass 1: Compare (5, 8) -> No swap. [8] is now sorted.",
            "Pass 2: Compare (1, 4) -> No swap",
            "Pass 2: Compare (4, 2) -> Swap -> [1, 2, 4, 5, 8]",
            "Pass 3: No swaps performed -> Early termination -> Sorted!"
        )
    ),

    "selection_sort": AlgorithmGuide(
        id="selection_sort",
        name="Selection Sort",
        tagline="In-place comparison sort that repeatedly selects the minimum element from the unsorted portion.",
        introduction=(
            "Selection Sort is an intuitive comparison sorting algorithm that divides the array into "
            "two conceptual partitions: a sorted prefix on the left, and an unsorted suffix on the right. "
            "In each cycle, it searches the entire unsorted suffix to find the absolute minimum element "
            "and swaps it into the next available slot."
        ),
        working_principle=(
            "Maintain a boundary between the sorted left section and unsorted right section. "
            "Scan the unsorted section from left to right, finding the index of the minimum element. "
            "Once found, swap it with the element at the beginning of the unsorted section. "
            "Advance the boundary one position to the right."
        ),
        step_by_step=(
            "1. Initialize the boundary index i = 0.",
            "2. Find the minimum element in the subarray from index i to n-1.",
            "3. Swap that minimum element with the element at index i.",
            "4. Increment boundary i by 1.",
            "5. Repeat steps 2–4 until i reaches the end of the array."
        ),
        pseudocode=(
            "procedure SelectionSort(A : list of sortable items)\n"
            "    n := length(A)\n"
            "    for i := 0 to n - 2 do\n"
            "        min_idx := i\n"
            "        for j := i + 1 to n - 1 do\n"
            "            if A[j] < A[min_idx] then\n"
            "                min_idx := j\n"
            "            end if\n"
            "        end for\n"
            "        if min_idx != i then\n"
            "            swap(A[i], A[min_idx])\n"
            "        end if\n"
            "    end for\n"
            "end procedure"
        ),
        best_case="O(n²)",
        avg_case="O(n²)",
        worst_case="O(n²)",
        space_complexity="O(1)",
        complexity_explanation=(
            "• Best, Average, and Worst Case O(n²): Regardless of input arrangement, the algorithm always scans "
            "the entire remaining unsorted subarray to confirm the minimum, performing exactly n(n-1)/2 comparisons."
        ),
        is_stable=False,
        stability_explanation="Unstable: Swapping non-adjacent elements over long distances can move an element past an identical key, reversing their initial relative order.",
        is_in_place=True,
        in_place_explanation="In-Place: Uses only O(1) auxiliary storage for loop counters and index variables.",
        advantages=(
            "Minimal number of memory writes: Performs at most (n - 1) swaps total across the entire run.",
            "Superior when memory write operations are significantly more expensive than reads (e.g. EEPROM / Flash memory).",
            "In-place sorting requiring strictly O(1) auxiliary memory."
        ),
        disadvantages=(
            "Strictly O(n²) time complexity even on already sorted datasets (non-adaptive).",
            "Generally unstable."
        ),
        practical_applications=(
            "Embedded systems and microcontrollers writing to write-limited flash memory.",
            "Small lists where write cycles are costly.",
            "Educational demonstration of selection paradigms."
        ),
        example_input=(64, 25, 12, 22, 11),
        example_output=(11, 12, 22, 25, 64),
        example_trace=(
            "Initial Array: [64, 25, 12, 22, 11]",
            "Pass 1: Scan unsorted portion -> Min is 11 at index 4 -> Swap with 64 -> [11, 25, 12, 22, 64]",
            "Pass 2: Scan [25, 12, 22, 64] -> Min is 12 at index 2 -> Swap with 25 -> [11, 12, 25, 22, 64]",
            "Pass 3: Scan [25, 22, 64] -> Min is 22 at index 3 -> Swap with 25 -> [11, 12, 22, 25, 64]",
            "Pass 4: Scan [25, 64] -> Min is 25 at index 3 -> Already in place -> [11, 12, 22, 25, 64]",
            "Sorted Output: [11, 12, 22, 25, 64]"
        )
    ),

    "insertion_sort": AlgorithmGuide(
        id="insertion_sort",
        name="Insertion Sort",
        tagline="Adaptive algorithm that builds the final sorted array one item at a time.",
        introduction=(
            "Insertion Sort works the same way many people sort playing cards in their hands. "
            "You take one card at a time from an unsorted deck and insert it into its proper position "
            "among the cards you have already sorted in your hand."
        ),
        working_principle=(
            "Consider the first element as a trivial sorted subarray of size 1. "
            "Take the next element (the 'key') and scan backward through the sorted prefix, "
            "shifting elements that are greater than the key one position to the right. "
            "Place the key into the newly vacated position."
        ),
        step_by_step=(
            "1. Iterate from index i = 1 to n - 1.",
            "2. Store current element A[i] in a variable called 'key'.",
            "3. Set pointer j = i - 1 (the end of the sorted prefix).",
            "4. While j >= 0 and A[j] > key, shift A[j] right to A[j + 1] and decrement j.",
            "5. Insert key into A[j + 1].",
            "6. Repeat until all elements have been inserted."
        ),
        pseudocode=(
            "procedure InsertionSort(A : list of sortable items)\n"
            "    for i := 1 to length(A) - 1 do\n"
            "        key := A[i]\n"
            "        j := i - 1\n"
            "        while j >= 0 and A[j] > key do\n"
            "            A[j + 1] := A[j]\n"
            "            j := j - 1\n"
            "        end while\n"
            "        A[j + 1] := key\n"
            "    end for\n"
            "end procedure"
        ),
        best_case="O(n)",
        avg_case="O(n²)",
        worst_case="O(n²)",
        space_complexity="O(1)",
        complexity_explanation=(
            "• Best Case O(n): When input is already sorted, the while loop condition fails immediately on each pass.\n"
            "• Worst Case O(n²): When input is reverse-sorted, every element must shift across the entire prefix.\n"
            "• Highly Adaptive: Runtime is proportional to O(n + d) where d is the number of inversions."
        ),
        is_stable=True,
        stability_explanation="Stable: Shifts elements only when strictly greater (A[j] > key), never swapping or displacing identical keys.",
        is_in_place=True,
        in_place_explanation="In-Place: Sorts directly inside the array using O(1) auxiliary storage for the key variable.",
        advantages=(
            "Fastest standard algorithm for very small arrays (N <= 20) due to low constant factors.",
            "Linear O(n) performance on already sorted or nearly-sorted datasets.",
            "Online algorithm: Can sort a live streaming list as items arrive one by one.",
            "Stable and in-place (O(1) memory)."
        ),
        disadvantages=(
            "Quadratic O(n²) scaling on large random or reverse-sorted lists.",
            "Requires many shift operations when elements are far from their target position."
        ),
        practical_applications=(
            "Base case for hybrid divide-and-conquer algorithms like Timsort (Python standard) and Introsort (C++ std::sort).",
            "Real-time sorting of continuous data streams.",
            "Sorting small datasets (N < 30) across high-performance system libraries."
        ),
        example_input=(12, 11, 13, 5, 6),
        example_output=(5, 6, 11, 12, 13),
        example_trace=(
            "Initial Array: [12, 11, 13, 5, 6]",
            "i = 1 (key = 11): 12 > 11 -> Shift 12 right -> Insert 11 -> [11, 12, 13, 5, 6]",
            "i = 2 (key = 13): 12 <= 13 -> No shift needed -> [11, 12, 13, 5, 6]",
            "i = 3 (key = 5): Shift 13, 12, 11 right -> Insert 5 -> [5, 11, 12, 13, 6]",
            "i = 4 (key = 6): Shift 13, 12, 11 right -> Insert 6 -> [5, 6, 11, 12, 13]",
            "Sorted Output: [5, 6, 11, 12, 13]"
        )
    ),

    "merge_sort": AlgorithmGuide(
        id="merge_sort",
        name="Merge Sort",
        tagline="Divide-and-conquer algorithm offering guaranteed O(n log n) runtime and stability.",
        introduction=(
            "Invented by John von Neumann in 1945, Merge Sort is a quintessential divide-and-conquer algorithm. "
            "It splits the input array into two equal halves recursively until individual single-element arrays "
            "remain, then merges those sorted sublists back together in linear time."
        ),
        working_principle=(
            "Divide: Recursively split the array down the middle into left and right subproblems until size is 1. "
            "Conquer: Single-element arrays are trivially sorted. "
            "Combine: Merge the two sorted subarrays by comparing their heads and appending the smaller into a temporary buffer."
        ),
        step_by_step=(
            "1. If the array length is 0 or 1, return (it is already sorted).",
            "2. Find the midpoint mid = (left + right) // 2.",
            "3. Recursively call MergeSort on left half: arr[left..mid].",
            "4. Recursively call MergeSort on right half: arr[mid+1..right].",
            "5. Merge the two sorted halves into an auxiliary buffer by taking the smaller element at each step.",
            "6. Copy the merged elements back into the original array."
        ),
        pseudocode=(
            "procedure MergeSort(A, left, right)\n"
            "    if left < right then\n"
            "        mid := (left + right) / 2\n"
            "        MergeSort(A, left, mid)\n"
            "        MergeSort(A, mid + 1, right)\n"
            "        Merge(A, left, mid, right)\n"
            "    end if\n"
            "end procedure"
        ),
        best_case="O(n log n)",
        avg_case="O(n log n)",
        worst_case="O(n log n)",
        space_complexity="O(n)",
        complexity_explanation=(
            "• Guaranteed O(n log n) in all cases (best, average, worst).\n"
            "• The recursion tree has depth log2(n), and at each level of the tree, merging takes O(n) work total.\n"
            "• Requires O(n) auxiliary space to hold elements during the merge phase."
        ),
        is_stable=True,
        stability_explanation="Stable: During merging, if left and right elements are equal (left[i] == right[j]), the left element is chosen first, preserving initial order.",
        is_in_place=False,
        in_place_explanation="Not In-Place: Standard array merge sort requires O(n) auxiliary memory for buffer allocations.",
        advantages=(
            "Guaranteed O(n log n) worst-case time complexity (no catastrophic worst-case behavior).",
            "Stable sorting algorithm.",
            "Excels at sorting linked lists without requiring extra memory allocations.",
            "Highly parallelizable and optimal for external sorting of files that exceed RAM."
        ),
        disadvantages=(
            "Requires O(n) auxiliary memory for array merges.",
            "Higher constant factor overhead than QuickSort for in-memory arrays."
        ),
        practical_applications=(
            "External sorting for multi-terabyte datasets stored on disks.",
            "Core foundation for Timsort used in Python, Java, and Android.",
            "Sorting linked lists in functional programming languages."
        ),
        example_input=(38, 27, 43, 3, 9, 82, 10),
        example_output=(3, 9, 10, 27, 38, 43, 82),
        example_trace=(
            "Initial Array: [38, 27, 43, 3, 9, 82, 10]",
            "Split: [38, 27, 43] and [3, 9, 82, 10]",
            "Split further to base cases: [38], [27], [43], [3], [9], [82], [10]",
            "Merge [38] & [27] -> [27, 38]",
            "Merge [27, 38] & [43] -> [27, 38, 43]",
            "Merge [3] & [9] -> [3, 9]; Merge [82] & [10] -> [10, 82]",
            "Merge [3, 9] & [10, 82] -> [3, 9, 10, 82]",
            "Final Merge: [27, 38, 43] & [3, 9, 10, 82] -> [3, 9, 10, 27, 38, 43, 82]"
        )
    ),

    "quick_sort": AlgorithmGuide(
        id="quick_sort",
        name="Quick Sort",
        tagline="High-performance divide-and-conquer sort using recursive partitioning around a pivot.",
        introduction=(
            "Developed by Tony Hoare in 1959, Quick Sort is one of the most widely used and influential "
            "sorting algorithms in computer history. It uses recursive partitioning around a pivot element "
            "to achieve blazing in-place sorting speed with exceptional cache locality."
        ),
        working_principle=(
            "Select a 'pivot' element from the array. Partition the array into two subarrays: "
            "elements less than the pivot to the left, and elements greater than the pivot to the right. "
            "The pivot is now in its exact final sorted position. Recursively apply QuickSort to the left and right subarrays."
        ),
        step_by_step=(
            "1. Choose a pivot element (e.g., Median-of-Three or last element).",
            "2. Partition: Reorder the array such that all elements < pivot come before it, and all > pivot come after.",
            "3. Swap pivot into its boundary index.",
            "4. Recursively apply QuickSort to the left sub-partition.",
            "5. Recursively apply QuickSort to the right sub-partition.",
            "6. Base case: Subarrays of size 0 or 1 are already sorted."
        ),
        pseudocode=(
            "procedure QuickSort(A, low, high)\n"
            "    if low < high then\n"
            "        p := Partition(A, low, high)\n"
            "        QuickSort(A, low, p - 1)\n"
            "        QuickSort(A, p + 1, high)\n"
            "    end if\n"
            "end procedure"
        ),
        best_case="O(n log n)",
        avg_case="O(n log n)",
        worst_case="O(n²)",
        space_complexity="O(log n)",
        complexity_explanation=(
            "• Average Case O(n log n): Balanced partitions yield a recursion tree depth of log2(n) with O(n) partitioning work per level.\n"
            "• Worst Case O(n²): Occurs when partitions are extremely unbalanced (e.g. pivot is always the min/max), depth becomes n.\n"
            "• Median-of-Three pivot selection virtually eliminates worst-case on sorted data."
        ),
        is_stable=False,
        stability_explanation="Unstable: Partition swaps elements across long distances around the pivot, which can reverse the relative order of equal keys.",
        is_in_place=True,
        in_place_explanation="In-Place: Does not allocate secondary arrays. Auxiliary space is limited to O(log n) call stack frames.",
        advantages=(
            "Typically 2x to 3x faster in practice than MergeSort or HeapSort due to tight inner loops and cache friendliness.",
            "In-place memory usage (only O(log n) stack space).",
            "Highly efficient on modern CPU architectures with pipelined memory caches."
        ),
        disadvantages=(
            "Unstable sorting algorithm.",
            "Worst-case O(n²) runtime if poor pivot selection occurs without safeguards."
        ),
        practical_applications=(
            "General-purpose standard library sorting (C qsort, C++ std::sort as part of Introsort).",
            "Large-scale in-memory database queries.",
            "Numerical analysis and machine learning sorting primitives."
        ),
        example_input=(10, 80, 30, 90, 40, 50, 70),
        example_output=(10, 30, 40, 50, 70, 80, 90),
        example_trace=(
            "Initial Array: [10, 80, 30, 90, 40, 50, 70]",
            "Pivot chosen: 70",
            "Partition: Elements < 70 move left -> [10, 30, 40, 50] | 70 | [90, 80]",
            "70 is now permanently placed at index 4.",
            "Recursively sort Left [10, 30, 40, 50] -> Sorted",
            "Recursively sort Right [90, 80] -> Swap -> [80, 90]",
            "Combined Array: [10, 30, 40, 50, 70, 80, 90]"
        )
    ),

    "heap_sort": AlgorithmGuide(
        id="heap_sort",
        name="Heap Sort",
        tagline="In-place comparison sort with guaranteed O(n log n) worst-case using a binary max-heap.",
        introduction=(
            "Invented by J. W. J. Williams in 1964, Heap Sort is a comparison-based sorting algorithm "
            "that leverages the properties of a Binary Heap data structure. It combines the guaranteed "
            "O(n log n) worst-case runtime of Merge Sort with the strictly in-place O(1) memory profile of Selection Sort."
        ),
        working_principle=(
            "Phase 1 (Heap Construction): Reorganize the unsorted array in-place into a Max-Heap where each parent node is >= its children. "
            "Phase 2 (Sorting Extraction): The largest element is at index 0 (root). Swap it with the last element of the heap, "
            "shrink the heap boundary by 1, and restore the max-heap property via sift-down (heapify). Repeat until 1 element remains."
        ),
        step_by_step=(
            "1. Build a Max-Heap from the input array in O(n) time starting from index n//2 - 1 down to 0.",
            "2. At this point, the maximum element is at index 0.",
            "3. Swap element A[0] with the last element in the heap A[heap_size - 1].",
            "4. Decrement heap_size by 1 (the element moved to the end is now sorted).",
            "5. Call sift_down(0) on the root to restore the Max-Heap property.",
            "6. Repeat steps 3–5 until heap_size becomes 1."
        ),
        pseudocode=(
            "procedure HeapSort(A : list of sortable items)\n"
            "    BuildMaxHeap(A)\n"
            "    for i := length(A) - 1 down to 1 do\n"
            "        swap(A[0], A[i])\n"
            "        Heapify(A, 0, i)\n"
            "    end for\n"
            "end procedure"
        ),
        best_case="O(n log n)",
        avg_case="O(n log n)",
        worst_case="O(n log n)",
        space_complexity="O(1)",
        complexity_explanation=(
            "• Guaranteed O(n log n) in all cases (best, average, worst).\n"
            "• Building the heap takes O(n) time.\n"
            "• Extracting n elements, each taking O(log n) sift-down steps, totals O(n log n)."
        ),
        is_stable=False,
        stability_explanation="Unstable: Heapify operations swap elements across non-adjacent tree branches, which can displace equal elements.",
        is_in_place=True,
        in_place_explanation="In-Place: Entire binary heap tree is mapped directly onto array indices (left = 2i+1, right = 2i+2) using O(1) auxiliary memory.",
        advantages=(
            "Guaranteed O(n log n) worst-case time complexity (no O(n²) degradation).",
            "Strictly in-place sorting requiring O(1) auxiliary space.",
            "Ideal for real-time and mission-critical systems where predictable runtime bounds are required."
        ),
        disadvantages=(
            "Poor CPU cache locality because parent and child index calculations jump across distant memory addresses.",
            "Generally slower in practice than QuickSort by a constant factor of 2x to 3x."
        ),
        practical_applications=(
            "Safety-critical real-time embedded systems (avionics, automotive) where O(n²) worst cases cannot be tolerated.",
            "Fallback algorithm in Introsort when QuickSort recursion depth exceeds 2 * log(n).",
            "Priority queue scheduling algorithms in operating systems."
        ),
        example_input=(4, 10, 3, 5, 1),
        example_output=(1, 3, 4, 5, 10),
        example_trace=(
            "Initial Array: [4, 10, 3, 5, 1]",
            "Build Max-Heap -> [10, 5, 3, 4, 1] (Root 10 is max)",
            "Step 1: Swap 10 with 1 -> [1, 5, 3, 4, 10]. Sift down 1 -> [5, 4, 3, 1, 10]",
            "Step 2: Swap 5 with 1 -> [1, 4, 3, 5, 10]. Sift down 1 -> [4, 1, 3, 5, 10]",
            "Step 3: Swap 4 with 3 -> [3, 1, 4, 5, 10]. Sift down 3 -> [3, 1, 4, 5, 10]",
            "Step 4: Swap 3 with 1 -> [1, 3, 4, 5, 10]",
            "Sorted Output: [1, 3, 4, 5, 10]"
        )
    ),

    "shell_sort": AlgorithmGuide(
        id="shell_sort",
        name="Shell Sort",
        tagline="Diminishing increment sort that generalizes Insertion Sort across variable gap strides.",
        introduction=(
            "Invented by Donald Shell in 1959, Shell Sort was the first sorting algorithm to break the "
            "O(n²) barrier for comparison sorts. It generalizes Insertion Sort by allowing exchanges of "
            "elements that are far apart, progressively reducing the gap distance between compared elements."
        ),
        working_principle=(
            "Insertion Sort is slow because it moves elements only one position at a time. "
            "Shell Sort compares elements separated by a gap stride 'h'. As the gap sequence decreases "
            "(e.g., using Knuth's sequence h = 3h + 1 down to h = 1), the array becomes nearly sorted, "
            "allowing the final h=1 pass to run in near-linear time."
        ),
        step_by_step=(
            "1. Choose a decreasing gap sequence (e.g. Knuth sequence: ..., 40, 13, 4, 1).",
            "2. For each gap h, perform an h-interleaved Insertion Sort on elements separated by distance h.",
            "3. Reduce the gap to the next smaller value in the sequence.",
            "4. Repeat until gap h = 1 (standard Insertion Sort on a nearly sorted array).",
            "5. Array is now fully sorted."
        ),
        pseudocode=(
            "procedure ShellSort(A : list of sortable items)\n"
            "    n := length(A)\n"
            "    h := 1\n"
            "    while h < n / 3 do h := 3 * h + 1 end while\n"
            "    while h >= 1 do\n"
            "        for i := h to n - 1 do\n"
            "            temp := A[i]\n"
            "            j := i\n"
            "            while j >= h and A[j - h] > temp do\n"
            "                A[j] := A[j - h]\n"
            "                j := j - h\n"
            "            end while\n"
            "            A[j] := temp\n"
            "        end for\n"
            "        h := h / 3\n"
            "    end while\n"
            "end procedure"
        ),
        best_case="O(n log n)",
        avg_case="O(n^1.3 - n^1.5)",
        worst_case="O(n²)",
        space_complexity="O(1)",
        complexity_explanation=(
            "• Complexity heavily depends on the chosen gap sequence.\n"
            "• With Knuth's sequence (h = 3h + 1), worst-case is O(n^(3/2)) = O(n^1.5).\n"
            "• With Sedgewick's sequence, worst-case is O(n^(4/3)) = O(n^1.33).\n"
            "• In-place O(1) memory usage."
        ),
        is_stable=False,
        stability_explanation="Unstable: Elements jump across gaps of distance h, which can hop over identical keys and invert their relative positions.",
        is_in_place=True,
        in_place_explanation="In-Place: Modifies array in place with O(1) scalar auxiliary variables.",
        advantages=(
            "Much faster than simple O(n²) quadratic algorithms while having almost identical implementation simplicity.",
            "Strictly in-place O(1) memory usage.",
            "Sub-quadratic scaling without recursive call stack overhead (zero recursion depth)."
        ),
        disadvantages=(
            "Complexity analysis is mathematically intricate and varies wildly based on gap sequence.",
            "Unstable sorting algorithm."
        ),
        practical_applications=(
            "Embedded systems and legacy C standard libraries (e.g. uClibc).",
            "Situations where recursion depth is restricted or stack overflow is a hardware hazard.",
            "Medium-sized arrays (N < 2,000) where QuickSort recursion overhead is unwelcome."
        ),
        example_input=(35, 33, 42, 10, 14, 19, 27, 44),
        example_output=(10, 14, 19, 27, 33, 35, 42, 44),
        example_trace=(
            "Initial Array: [35, 33, 42, 10, 14, 19, 27, 44] (N = 8)",
            "Gap h = 4: Compare (35, 14), (33, 19), (42, 27), (10, 44) -> [14, 19, 27, 10, 35, 33, 42, 44]",
            "Gap h = 1: Array is now nearly sorted. Final insertion pass runs with minimal shifting.",
            "Sorted Output: [10, 14, 19, 27, 33, 35, 42, 44]"
        )
    ),

    "counting_sort": AlgorithmGuide(
        id="counting_sort",
        name="Counting Sort",
        tagline="Non-comparison integer sort running in linear O(n + k) time by counting key occurrences.",
        introduction=(
            "Counting Sort is a non-comparison integer sorting algorithm invented by Harold H. Seward in 1954. "
            "By abandoning pairwise element comparisons, Counting Sort bypasses the mathematical "
            "Ω(n log n) lower bound, achieving pure linear O(n + k) performance where k is the key range."
        ),
        working_principle=(
            "Rather than comparing elements, Counting Sort tallies the exact frequency of each distinct value "
            "in a frequency array 'count[]'. It then computes prefix sums (running cumulative totals) to determine "
            "the exact output index position for each element, and places items into a secondary output array."
        ),
        step_by_step=(
            "1. Find the minimum and maximum values in the input array to determine range k = max - min + 1.",
            "2. Allocate a frequency count array of size k initialized to 0.",
            "3. Iterate through input, incrementing count[x - min] for each element x.",
            "4. Transform count array into cumulative prefix sums: count[i] += count[i - 1].",
            "5. Iterate backward through input array: place each element into output[count[x - min] - 1] and decrement count.",
            "6. Copy output back to input array."
        ),
        pseudocode=(
            "procedure CountingSort(A : list of integers)\n"
            "    min_val := min(A); max_val := max(A)\n"
            "    k := max_val - min_val + 1\n"
            "    count := array of k zeros\n"
            "    output := array of size length(A)\n"
            "    for each x in A do count[x - min_val]++\n"
            "    for i := 1 to k - 1 do count[i] += count[i - 1]\n"
            "    for i := length(A) - 1 down to 0 do\n"
            "        x := A[i]\n"
            "        output[count[x - min_val] - 1] := x\n"
            "        count[x - min_val]--\n"
            "    end for\n"
            "    copy output into A\n"
            "end procedure"
        ),
        best_case="O(n + k)",
        avg_case="O(n + k)",
        worst_case="O(n + k)",
        space_complexity="O(n + k)",
        complexity_explanation=(
            "• Strictly linear O(n + k) runtime across all cases.\n"
            "• n is the number of elements; k is the range between maximum and minimum values.\n"
            "• Highly efficient when k <= O(n), but degenerates when k is massive (e.g. k = 10^9)."
        ),
        is_stable=True,
        stability_explanation="Stable: Traversing the input array in reverse while placing elements into output preserves the original order of duplicate keys.",
        is_in_place=False,
        in_place_explanation="Not In-Place: Requires O(k) memory for frequency counters and O(n) memory for the output buffer.",
        advantages=(
            "Pure linear O(n + k) execution time, defeating the Ω(n log n) comparison barrier.",
            "Stable sorting algorithm.",
            "Optimal when sorting small-range integer keys or characters."
        ),
        disadvantages=(
            "Restricted to integer or discrete hashable keys.",
            "Excessive O(k) memory consumption if key range k is significantly larger than N."
        ),
        practical_applications=(
            "Subroutine for Radix Sort.",
            "Sorting age demographics (0–120), exam scores (0–100), or pixel color channels (0–255).",
            "Counting item frequencies in data warehouse analytics."
        ),
        example_input=(4, 2, 2, 8, 3, 3, 1),
        example_output=(1, 2, 2, 3, 3, 4, 8),
        example_trace=(
            "Initial Array: [4, 2, 2, 8, 3, 3, 1] (Range 1 to 8)",
            "Tally Frequencies: 1:1, 2:2, 3:2, 4:1, 8:1",
            "Cumulative Prefix Sums determine starting output indices.",
            "Place items stably backward into output buffer.",
            "Sorted Output: [1, 2, 2, 3, 3, 4, 8]"
        )
    ),

    "radix_sort": AlgorithmGuide(
        id="radix_sort",
        name="Radix Sort (LSD)",
        tagline="Multi-pass linear integer sort that processes elements digit by digit using stable sub-sorting.",
        introduction=(
            "Radix Sort dates back to punch-card tabulating machines engineered by Herman Hollerith in 1887. "
            "It is a non-comparison integer sorting algorithm that avoids direct comparisons by sorting "
            "numbers digit by digit, from the Least Significant Digit (LSD) to the Most Significant Digit (MSD)."
        ),
        working_principle=(
            "For numbers with 'd' digits in base 'b' (typically base 10), Radix Sort executes d passes of a "
            "stable sub-sort (such as Counting Sort). Because each sub-sort is stable, higher-order digit passes "
            "preserve the ordering established by preceding lower-order digit passes."
        ),
        step_by_step=(
            "1. Normalize elements if negative values are present by subtracting the minimum offset.",
            "2. Find the maximum element to determine the number of digits 'd'.",
            "3. Initialize exponent exp = 1 (representing 1s place, 10s place, 100s place...).",
            "4. Perform a stable Counting Sort pass based solely on the current digit (val // exp) % 10.",
            "5. Multiply exp by 10.",
            "6. Repeat steps 4–5 until exp exceeds the maximum value.",
            "7. Restore negative offsets if applicable."
        ),
        pseudocode=(
            "procedure RadixSortLSD(A : list of non-negative integers)\n"
            "    max_val := max(A)\n"
            "    exp := 1\n"
            "    while max_val / exp > 0 do\n"
            "        CountingSortByDigit(A, exp)\n"
            "        exp := exp * 10\n"
            "    end while\n"
            "end procedure"
        ),
        best_case="O(d · (n + k))",
        avg_case="O(d · (n + k))",
        worst_case="O(d · (n + k))",
        space_complexity="O(n + k)",
        complexity_explanation=(
            "• d is the maximum number of digits; k is the digit radix base (e.g. k = 10 for decimal).\n"
            "• For fixed word sizes (e.g. 32-bit or 64-bit integers), d is constant, yielding linear O(n) performance.\n"
            "• Auxiliary space O(n + k) is required by the stable bucket/counting subroutine."
        ),
        is_stable=True,
        stability_explanation="Stable: Relies strictly on a stable sub-sort (Counting Sort) during each digit pass to ensure previous digit rankings are preserved.",
        is_in_place=False,
        in_place_explanation="Not In-Place: Requires temporary bucket buffers proportional to array length N.",
        advantages=(
            "Linear O(d · n) execution time for fixed-length keys, faster than O(n log n) comparison algorithms for large N.",
            "Completely stable sorting algorithm.",
            "Can sort arbitrary multi-part keys (e.g. dates, telephone numbers, IP addresses)."
        ),
        disadvantages=(
            "Higher constant factors and memory overhead than QuickSort for smaller arrays.",
            "Requires numbers to be represented in discrete digit/character representations."
        ),
        practical_applications=(
            "Sorting IP addresses and postal ZIP codes.",
            "High-throughput network packet classification in routers.",
            "GPU-accelerated radix sorting in game engines and graphics pipelines."
        ),
        example_input=(170, 45, 75, 90, 802, 24, 2, 66),
        example_output=(2, 24, 45, 66, 75, 90, 170, 802),
        example_trace=(
            "Initial Array: [170, 045, 075, 090, 802, 024, 002, 066]",
            "Pass 1 (1s digit): Sort by last digit -> [170, 090, 802, 002, 024, 045, 075, 066]",
            "Pass 2 (10s digit): Sort by middle digit -> [802, 002, 024, 045, 066, 170, 075, 090]",
            "Pass 3 (100s digit): Sort by first digit -> [002, 024, 045, 066, 075, 090, 170, 802]",
            "Sorted Output: [2, 24, 45, 66, 75, 90, 170, 802]"
        )
    )
}

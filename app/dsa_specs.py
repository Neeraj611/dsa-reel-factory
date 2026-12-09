"""Canonical DSA specifications, verified code, and executable test suites."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class DSASpec:
    topic_id: str
    title: str
    template_family: str
    function_name: str
    expected_time: str
    expected_space: str
    sample_input_display: str
    sample_output_display: str
    reference_code: str
    algorithm_steps: list[str]
    test_cases: list[tuple[tuple[Any, ...], Any]]
    required_keywords: tuple[str, ...]
    normalizer: Callable[[Any], Any] | None = None


def _norm_two_sum(res: Any) -> list[int]:
    return sorted(list(res))


DSA_SPECS: dict[str, DSASpec] = {
    "two_sum": DSASpec(
        topic_id="two_sum",
        title="Two Sum using HashMap",
        template_family="hashmap",
        function_name="two_sum",
        expected_time="O(n)",
        expected_space="O(n)",
        sample_input_display="nums = [2, 7, 11, 15], target = 9",
        sample_output_display="[0, 1]",
        reference_code=(
            "def two_sum(nums, target):\n"
            "    seen = {}\n"
            "    for i, num in enumerate(nums):\n"
            "        comp = target - num\n"
            "        if comp in seen:\n"
            "            return [seen[comp], i]\n"
            "        seen[num] = i\n"
            "    return []"
        ),
        algorithm_steps=[
            "Create an empty HashMap `seen` to store value -> index.",
            "Iterate through `nums` with index `i` and current value `num`.",
            "Compute `complement = target - num`.",
            "If `complement` exists in `seen`, return `[seen[complement], i]`.",
            "Otherwise store `seen[num] = i` and continue.",
        ],
        test_cases=[
            (([2, 7, 11, 15], 9), [0, 1]),
            (([3, 2, 4], 6), [1, 2]),
            (([3, 3], 6), [0, 1]),
            (([-1, -2, -3, -4, -5], -8), [2, 4]),
        ],
        required_keywords=("target", "seen", "complement"),
        normalizer=_norm_two_sum,
    ),
    "hashmap_intro": DSASpec(
        topic_id="hashmap_intro",
        title="Frequency Count using HashMap",
        template_family="hashmap",
        function_name="freq_map",
        expected_time="O(n)",
        expected_space="O(n)",
        sample_input_display="nums = [2, 7, 2, 11, 7, 2]",
        sample_output_display="{2: 3, 7: 2, 11: 1}",
        reference_code=(
            "def freq_map(nums):\n"
            "    freq = {}\n"
            "    for x in nums:\n"
            "        freq[x] = freq.get(x, 0) + 1\n"
            "    return freq"
        ),
        algorithm_steps=[
            "Initialize an empty HashMap `freq`.",
            "Loop over every element `x` in `nums`.",
            "Increment count `freq[x] = freq.get(x, 0) + 1` in O(1) average time.",
            "Return the frequency dictionary.",
        ],
        test_cases=[
            (([2, 7, 2, 11, 7, 2],), {2: 3, 7: 2, 11: 1}),
            (([1],), {1: 1}),
            (([],), {}),
        ],
        required_keywords=("freq",),
    ),
    "arrays": DSASpec(
        topic_id="arrays",
        title="Maximum Subarray (Kadane's Algorithm)",
        template_family="arrays",
        function_name="max_subarray",
        expected_time="O(n)",
        expected_space="O(1)",
        sample_input_display="nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]",
        sample_output_display="6",
        reference_code=(
            "def max_subarray(nums):\n"
            "    curr_sum = best_sum = nums[0]\n"
            "    for num in nums[1:]:\n"
            "        curr_sum = max(num, curr_sum + num)\n"
            "        best_sum = max(best_sum, curr_sum)\n"
            "    return best_sum"
        ),
        algorithm_steps=[
            "Initialize `curr_sum` and `best_sum` with `nums[0]`.",
            "For each next number, decide: extend current subarray or start fresh at `num`.",
            "Update `best_sum = max(best_sum, curr_sum)` at every step.",
            "Return `best_sum` after one single O(n) pass.",
        ],
        test_cases=[
            (([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6),
            (([1],), 1),
            (([5, 4, -1, 7, 8],), 23),
            (([-3, -1, -2],), -1),
        ],
        required_keywords=("curr", "best"),
    ),
    "binary_search": DSASpec(
        topic_id="binary_search",
        title="Binary Search on Sorted Array",
        template_family="binary_search",
        function_name="binary_search",
        expected_time="O(log n)",
        expected_space="O(1)",
        sample_input_display="nums = [2, 5, 8, 12, 16, 23, 38], target = 23",
        sample_output_display="5",
        reference_code=(
            "def binary_search(nums, target):\n"
            "    left, right = 0, len(nums) - 1\n"
            "    while left <= right:\n"
            "        mid = (left + right) // 2\n"
            "        if nums[mid] == target:\n"
            "            return mid\n"
            "        if nums[mid] < target:\n"
            "            left = mid + 1\n"
            "        else:\n"
            "            right = mid - 1\n"
            "    return -1"
        ),
        algorithm_steps=[
            "Set `left = 0` and `right = len(nums) - 1`.",
            "Compute `mid = (left + right) // 2`.",
            "If `nums[mid] == target`, return `mid`.",
            "If `nums[mid] < target`, discard left half (`left = mid + 1`), else discard right half (`right = mid - 1`).",
        ],
        test_cases=[
            (([2, 5, 8, 12, 16, 23, 38], 23), 5),
            (([2, 5, 8, 12, 16, 23, 38], 2), 0),
            (([2, 5, 8, 12, 16, 23, 38], 99), -1),
        ],
        required_keywords=("left", "right", "mid"),
    ),
    "sorting": DSASpec(
        topic_id="sorting",
        title="Bubble Sort Step-by-Step",
        template_family="sorting",
        function_name="bubble_sort",
        expected_time="O(n^2)",
        expected_space="O(1)",
        sample_input_display="nums = [5, 1, 4, 2, 8]",
        sample_output_display="[1, 2, 4, 5, 8]",
        reference_code=(
            "def bubble_sort(nums):\n"
            "    arr = list(nums)\n"
            "    n = len(arr)\n"
            "    for i in range(n):\n"
            "        swapped = False\n"
            "        for j in range(0, n - i - 1):\n"
            "            if arr[j] > arr[j + 1]:\n"
            "                arr[j], arr[j + 1] = arr[j + 1], arr[j]\n"
            "                swapped = True\n"
            "        if not swapped:\n"
            "            break\n"
            "    return arr"
        ),
        algorithm_steps=[
            "Compare adjacent elements `arr[j]` and `arr[j + 1]`.",
            "Swap them if `arr[j] > arr[j + 1]` so larger values bubble right.",
            "After each pass, the largest unsorted element settles at the end.",
            "Stop early if a full pass has zero swaps.",
        ],
        test_cases=[
            (([5, 1, 4, 2, 8],), [1, 2, 4, 5, 8]),
            (([3, 2, 1],), [1, 2, 3]),
            (([1, 2, 3],), [1, 2, 3]),
        ],
        required_keywords=("for", "if"),
    ),
    "recursion": DSASpec(
        topic_id="recursion",
        title="Recursion & Call Stack (Factorial)",
        template_family="recursion",
        function_name="factorial",
        expected_time="O(n)",
        expected_space="O(n)",
        sample_input_display="n = 4",
        sample_output_display="24",
        reference_code=(
            "def factorial(n):\n"
            "    if n <= 1:\n"
            "        return 1\n"
            "    return n * factorial(n - 1)"
        ),
        algorithm_steps=[
            "Check base case: if `n <= 1`, return `1` to stop recursion.",
            "Push recursive call `factorial(n - 1)` onto the call stack.",
            "Unwind stack frames by multiplying `n * result`.",
            "Return final product `24` for `n = 4`.",
        ],
        test_cases=[
            ((4,), 24),
            ((5,), 120),
            ((0,), 1),
            ((1,), 1),
        ],
        required_keywords=("return", "factorial"),
    ),
    "linked_list": DSASpec(
        topic_id="linked_list",
        title="Reverse a Linked List",
        template_family="linked_list",
        function_name="reverse_list_values",
        expected_time="O(n)",
        expected_space="O(1)",
        sample_input_display="1 -> 2 -> 3 -> 4 -> None",
        sample_output_display="4 -> 3 -> 2 -> 1 -> None",
        reference_code=(
            "def reverse_list_values(values):\n"
            "    class Node:\n"
            "        def __init__(self, val, nxt=None):\n"
            "            self.val, self.next = val, nxt\n"
            "    head = None\n"
            "    for v in reversed(values):\n"
            "        head = Node(v, head)\n"
            "    prev, curr = None, head\n"
            "    while curr:\n"
            "        nxt = curr.next\n"
            "        curr.next = prev\n"
            "        prev = curr\n"
            "        curr = nxt\n"
            "    out = []\n"
            "    while prev:\n"
            "        out.append(prev.val)\n"
            "        prev = prev.next\n"
            "    return out"
        ),
        algorithm_steps=[
            "Track three pointers: `prev = None`, `curr = head`, `nxt`.",
            "Save `nxt = curr.next` before breaking the link.",
            "Reverse pointer: `curr.next = prev`.",
            "Advance `prev = curr` and `curr = nxt` until `curr` is `None`.",
        ],
        test_cases=[
            (([1, 2, 3, 4],), [4, 3, 2, 1]),
            (([10, 20],), [20, 10]),
            (([],), []),
        ],
        required_keywords=("prev", "curr"),
    ),
    "stack_queue": DSASpec(
        topic_id="stack_queue",
        title="Valid Parentheses using Stack",
        template_family="stack_queue",
        function_name="is_valid_parentheses",
        expected_time="O(n)",
        expected_space="O(n)",
        sample_input_display='s = "({[]})"',
        sample_output_display="True",
        reference_code=(
            "def is_valid_parentheses(s):\n"
            "    stack = []\n"
            "    pairs = {')': '(', ']': '[', '}': '{'}\n"
            "    for ch in s:\n"
            "        if ch in '([{':\n"
            "            stack.append(ch)\n"
            "        elif not stack or stack.pop() != pairs.get(ch):\n"
            "            return False\n"
            "    return len(stack) == 0"
        ),
        algorithm_steps=[
            "Create an empty `stack` to hold opening brackets.",
            "Push `(`, `[`, `{` onto the stack (LIFO).",
            "For closing brackets, pop top and verify it matches the pair.",
            "Return `True` only if stack is empty at the end.",
        ],
        test_cases=[
            (("({[]})",), True),
            (("()[]{}",), True),
            (("(]",), False),
            (("([)]",), False),
        ],
        required_keywords=("stack",),
    ),
}


def get_spec(topic_id: str) -> DSASpec:
    """Return canonical DSASpec for a topic_id (defaults to two_sum if unknown)."""
    return DSA_SPECS.get(topic_id, DSA_SPECS["two_sum"])

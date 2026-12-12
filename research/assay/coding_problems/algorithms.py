# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The bank's small-algorithm problems: sorting, merging, subarrays, inversions."""

from research.assay.coding import CodingProblem
from research.assay.coding_problems.problem import make_problem as _p


def algorithm_problems() -> list[CodingProblem]:
    return [
        # ── algorithms (second_largest dropped — already in lists) ──
        _p(
            "bubble_sort",
            "bsort",
            "def bubble_sort(xs: list[int]) -> list[int]",
            "a new list with the elements of xs sorted ascending (bubble sort); do not mutate the input.",
            "from bsort import bubble_sort\n\n\ndef test_basic() -> None:\n    assert bubble_sort([3, 1, 2]) == [1, 2, 3]\n\n\ndef test_dups() -> None:\n    assert bubble_sort([5, 5, 1, 5]) == [1, 5, 5, 5]\n",
            "from bsort import bubble_sort\n\n\ndef test_empty() -> None:\n    assert bubble_sort([]) == []\n\n\ndef test_sorted() -> None:\n    assert bubble_sort([1, 2, 3, 4]) == [1, 2, 3, 4]\n\n\ndef test_neg() -> None:\n    assert bubble_sort([0, -2, 4, -1]) == [-2, -1, 0, 4]\n",
        ),
        _p(
            "merge_two_sorted",
            "mts",
            "def merge_two_sorted(a: list[int], b: list[int]) -> list[int]",
            "merge two ascending-sorted lists into a single new ascending-sorted list containing all elements.",
            "from mts import merge_two_sorted\n\n\ndef test_interleave() -> None:\n    assert merge_two_sorted([1, 4, 7], [2, 3, 8]) == [1, 2, 3, 4, 7, 8]\n\n\ndef test_one_empty() -> None:\n    assert merge_two_sorted([], [2, 5]) == [2, 5]\n",
            "from mts import merge_two_sorted\n\n\ndef test_both_empty() -> None:\n    assert merge_two_sorted([], []) == []\n\n\ndef test_dups() -> None:\n    assert merge_two_sorted([1, 1, 2], [1, 3]) == [1, 1, 1, 2, 3]\n\n\ndef test_disjoint() -> None:\n    assert merge_two_sorted([5, 6], [1, 2]) == [1, 2, 5, 6]\n",
        ),
        _p(
            "max_subarray",
            "ms",
            "def max_subarray_sum(xs: list[int]) -> int",
            "the maximum sum of any non-empty contiguous subarray (Kadane); assume xs is non-empty.",
            "from ms import max_subarray_sum\n\n\ndef test_mixed() -> None:\n    assert max_subarray_sum([-2, 1, -3, 4, -1, 2, 1, -5, 4]) == 6\n\n\ndef test_allneg() -> None:\n    assert max_subarray_sum([-3, -1, -2]) == -1\n",
            "from ms import max_subarray_sum\n\n\ndef test_single() -> None:\n    assert max_subarray_sum([5]) == 5\n\n\ndef test_allpos() -> None:\n    assert max_subarray_sum([1, 2, 3]) == 6\n\n\ndef test_tail() -> None:\n    assert max_subarray_sum([-1, -2, 5, -1]) == 5\n",
        ),
        _p(
            "longest_increasing_run",
            "lir",
            "def longest_increasing_run(xs: list[int]) -> int",
            "the length of the longest strictly increasing contiguous run in xs; 0 for an empty list.",
            "from lir import longest_increasing_run\n\n\ndef test_mid() -> None:\n    assert longest_increasing_run([1, 2, 1, 2, 3, 4, 1]) == 4\n\n\ndef test_flat() -> None:\n    assert longest_increasing_run([3, 3, 3]) == 1\n",
            "from lir import longest_increasing_run\n\n\ndef test_empty() -> None:\n    assert longest_increasing_run([]) == 0\n\n\ndef test_all_up() -> None:\n    assert longest_increasing_run([1, 2, 3, 4, 5]) == 5\n\n\ndef test_strict() -> None:\n    assert longest_increasing_run([5, 1, 2, 2, 3]) == 2\n",
        ),
        _p(
            "is_sorted",
            "iss",
            "def is_sorted(xs: list[int]) -> bool",
            "True if xs is sorted non-decreasing (equal adjacent allowed); empty and single-element lists are sorted.",
            "from iss import is_sorted\n\n\ndef test_yes() -> None:\n    assert is_sorted([1, 2, 2, 3]) is True\n\n\ndef test_no() -> None:\n    assert is_sorted([1, 3, 2]) is False\n",
            "from iss import is_sorted\n\n\ndef test_empty() -> None:\n    assert is_sorted([]) is True\n\n\ndef test_single() -> None:\n    assert is_sorted([7]) is True\n\n\ndef test_desc() -> None:\n    assert is_sorted([3, 2, 1]) is False\n",
        ),
        _p(
            "find_missing_number",
            "fmn",
            "def find_missing_number(xs: list[int]) -> int",
            "xs holds n distinct ints, a subset of 0..n with exactly one missing; return the missing value (any order).",
            "from fmn import find_missing_number\n\n\ndef test_mid() -> None:\n    assert find_missing_number([0, 1, 3]) == 2\n\n\ndef test_first() -> None:\n    assert find_missing_number([1, 2, 3]) == 0\n",
            "from fmn import find_missing_number\n\n\ndef test_last() -> None:\n    assert find_missing_number([0, 1, 2]) == 3\n\n\ndef test_only() -> None:\n    assert find_missing_number([0]) == 1\n\n\ndef test_unordered() -> None:\n    assert find_missing_number([3, 0, 1, 4]) == 2\n",
        ),
        _p(
            "move_zeroes_to_end",
            "mze",
            "def move_zeroes_to_end(xs: list[int]) -> list[int]",
            "a new list with all zeroes moved to the end, preserving the relative order of the non-zero elements.",
            "from mze import move_zeroes_to_end\n\n\ndef test_basic() -> None:\n    assert move_zeroes_to_end([0, 1, 0, 3, 12]) == [1, 3, 12, 0, 0]\n\n\ndef test_order() -> None:\n    assert move_zeroes_to_end([4, 0, 5, 0, 6]) == [4, 5, 6, 0, 0]\n",
            "from mze import move_zeroes_to_end\n\n\ndef test_no_zero() -> None:\n    assert move_zeroes_to_end([1, 2, 3]) == [1, 2, 3]\n\n\ndef test_all_zero() -> None:\n    assert move_zeroes_to_end([0, 0, 0]) == [0, 0, 0]\n\n\ndef test_neg() -> None:\n    assert move_zeroes_to_end([0, -1, 0, -2]) == [-1, -2, 0, 0]\n",
        ),
        _p(
            "count_inversions",
            "ci",
            "def count_inversions(xs: list[int]) -> int",
            "the number of index pairs (i, j) with i < j and xs[i] > xs[j].",
            "from ci import count_inversions\n\n\ndef test_some() -> None:\n    assert count_inversions([2, 4, 1, 3, 5]) == 3\n\n\ndef test_sorted() -> None:\n    assert count_inversions([1, 2, 3]) == 0\n",
            "from ci import count_inversions\n\n\ndef test_reverse() -> None:\n    assert count_inversions([3, 2, 1]) == 3\n\n\ndef test_empty() -> None:\n    assert count_inversions([]) == 0\n\n\ndef test_dups() -> None:\n    assert count_inversions([1, 3, 2, 3, 1]) == 4\n",
        ),
        _p(
            "kth_largest",
            "kl",
            "def kth_largest(xs: list[int], k: int) -> int",
            "the k-th largest element by descending position (1-indexed, duplicates counted); assume 1 <= k <= len(xs).",
            "from kl import kth_largest\n\n\ndef test_first() -> None:\n    assert kth_largest([3, 1, 4, 1, 5], 1) == 5\n\n\ndef test_third() -> None:\n    assert kth_largest([3, 1, 4, 1, 5], 3) == 3\n",
            "from kl import kth_largest\n\n\ndef test_with_dups() -> None:\n    assert kth_largest([2, 2, 2], 2) == 2\n\n\ndef test_last() -> None:\n    assert kth_largest([10, 20, 30], 3) == 10\n\n\ndef test_neg() -> None:\n    assert kth_largest([-1, -5, -3], 2) == -3\n",
        ),
        _p(
            "dedup_sorted",
            "dsorted",
            "def dedup_sorted(xs: list[int]) -> list[int]",
            "given an ascending-sorted list, a new list with consecutive duplicates collapsed to one each, order preserved.",
            "from dsorted import dedup_sorted\n\n\ndef test_basic() -> None:\n    assert dedup_sorted([1, 1, 2, 3, 3, 3]) == [1, 2, 3]\n\n\ndef test_none() -> None:\n    assert dedup_sorted([1, 2, 3]) == [1, 2, 3]\n",
            "from dsorted import dedup_sorted\n\n\ndef test_empty() -> None:\n    assert dedup_sorted([]) == []\n\n\ndef test_all_same() -> None:\n    assert dedup_sorted([4, 4, 4, 4]) == [4]\n\n\ndef test_neg() -> None:\n    assert dedup_sorted([-2, -2, 0, 0, 1]) == [-2, 0, 1]\n",
        ),
        _p(
            "lcs_length",
            "lcs",
            "def longest_common_subsequence_length(a: str, b: str) -> int",
            "the length of the longest common subsequence of strings a and b (in order, not necessarily contiguous).",
            "from lcs import longest_common_subsequence_length\n\n\ndef test_basic() -> None:\n    assert longest_common_subsequence_length('abcde', 'ace') == 3\n\n\ndef test_none() -> None:\n    assert longest_common_subsequence_length('abc', 'def') == 0\n",
            "from lcs import longest_common_subsequence_length\n\n\ndef test_empty() -> None:\n    assert longest_common_subsequence_length('', 'abc') == 0\n\n\ndef test_same() -> None:\n    assert longest_common_subsequence_length('hello', 'hello') == 5\n\n\ndef test_partial() -> None:\n    assert longest_common_subsequence_length('AGGTAB', 'GXTXAYB') == 4\n",
        ),
    ]

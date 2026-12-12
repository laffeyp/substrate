# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The bank's list and dict problems: flattening, rotation, grouping, sums."""

from research.assay.coding import CodingProblem
from research.assay.coding_problems.problem import make_problem as _p


def list_problems() -> list[CodingProblem]:
    return [
        # ── lists / dicts ──
        _p(
            "flatten_one_level",
            "fl",
            "def flatten_one_level(xss: list[list[int]]) -> list[int]",
            "concatenate the sublists of `xss` into a single flat list, left to right (one level only).",
            "from fl import flatten_one_level\n\n\ndef test_basic() -> None:\n    assert flatten_one_level([[1, 2], [3], [4, 5]]) == [1, 2, 3, 4, 5]\n\n\ndef test_empties() -> None:\n    assert flatten_one_level([[], [1], []]) == [1]\n",
            "from fl import flatten_one_level\n\n\ndef test_single() -> None:\n    assert flatten_one_level([[7, 8, 9]]) == [7, 8, 9]\n\n\ndef test_none() -> None:\n    assert flatten_one_level([]) == []\n\n\ndef test_negs() -> None:\n    assert flatten_one_level([[-1], [0, -2]]) == [-1, 0, -2]\n",
        ),
        _p(
            "dedup_preserve_order",
            "dpo",
            "def dedup_preserve_order(xs: list[int]) -> list[int]",
            "return xs with duplicates removed, keeping the first occurrence of each value in original order.",
            "from dpo import dedup_preserve_order\n\n\ndef test_dups() -> None:\n    assert dedup_preserve_order([1, 2, 1, 3, 2]) == [1, 2, 3]\n\n\ndef test_clean() -> None:\n    assert dedup_preserve_order([4, 5, 6]) == [4, 5, 6]\n",
            "from dpo import dedup_preserve_order\n\n\ndef test_all_same() -> None:\n    assert dedup_preserve_order([9, 9, 9]) == [9]\n\n\ndef test_empty() -> None:\n    assert dedup_preserve_order([]) == []\n\n\ndef test_order() -> None:\n    assert dedup_preserve_order([3, 1, 3, 2, 1]) == [3, 1, 2]\n",
        ),
        _p(
            "rotate_left",
            "rl",
            "def rotate_left(xs: list[int], k: int) -> list[int]",
            "return xs rotated left by k positions; k>=0 and may exceed len(xs) (rotate by k mod len).",
            "from rl import rotate_left\n\n\ndef test_basic() -> None:\n    assert rotate_left([1, 2, 3, 4], 1) == [2, 3, 4, 1]\n\n\ndef test_wrap() -> None:\n    assert rotate_left([1, 2, 3], 4) == [2, 3, 1]\n",
            "from rl import rotate_left\n\n\ndef test_two() -> None:\n    assert rotate_left([10, 20, 30, 40], 2) == [30, 40, 10, 20]\n\n\ndef test_one() -> None:\n    assert rotate_left([7, 8, 9], 1) == [8, 9, 7]\n\n\ndef test_empty() -> None:\n    assert rotate_left([], 3) == []\n",
        ),
        _p(
            "running_max",
            "rmax",
            "def running_max(xs: list[int]) -> list[int]",
            "return the list whose i-th element is max(xs[0..i]); empty input yields empty output.",
            "from rmax import running_max\n\n\ndef test_basic() -> None:\n    assert running_max([1, 3, 2, 5, 4]) == [1, 3, 3, 5, 5]\n\n\ndef test_desc() -> None:\n    assert running_max([5, 4, 3]) == [5, 5, 5]\n",
            "from rmax import running_max\n\n\ndef test_negs() -> None:\n    assert running_max([-3, -5, -1]) == [-3, -3, -1]\n\n\ndef test_single() -> None:\n    assert running_max([7]) == [7]\n\n\ndef test_empty() -> None:\n    assert running_max([]) == []\n",
        ),
        _p(
            "most_common_element",
            "mce",
            "def most_common_element(xs: list[int]) -> int",
            "return the value with the highest count in xs; on ties return the one appearing first. xs is non-empty.",
            "from mce import most_common_element\n\n\ndef test_basic() -> None:\n    assert most_common_element([1, 2, 2, 3, 2]) == 2\n\n\ndef test_tie() -> None:\n    assert most_common_element([5, 4, 5, 4]) == 5\n",
            "from mce import most_common_element\n\n\ndef test_single() -> None:\n    assert most_common_element([9]) == 9\n\n\ndef test_late() -> None:\n    assert most_common_element([1, 2, 3, 3]) == 3\n\n\ndef test_tie_first() -> None:\n    assert most_common_element([7, 8, 8, 7]) == 7\n",
        ),
        _p(
            "transpose",
            "tr",
            "def transpose(matrix: list[list[int]]) -> list[list[int]]",
            "return the transpose of a rectangular matrix (rows become columns); empty input yields empty list.",
            "from tr import transpose\n\n\ndef test_rect() -> None:\n    assert transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]\n\n\ndef test_square() -> None:\n    assert transpose([[1, 2], [3, 4]]) == [[1, 3], [2, 4]]\n",
            "from tr import transpose\n\n\ndef test_single_row() -> None:\n    assert transpose([[1, 2, 3]]) == [[1], [2], [3]]\n\n\ndef test_single_col() -> None:\n    assert transpose([[1], [2]]) == [[1, 2]]\n\n\ndef test_empty() -> None:\n    assert transpose([]) == []\n",
        ),
        _p(
            "merge_dicts_summing_values",
            "mds",
            "def merge_dicts_summing_values(a: dict[str, int], b: dict[str, int]) -> dict[str, int]",
            "merge a and b; for keys in both, the value is the sum; keys unique to either are kept as-is.",
            "from mds import merge_dicts_summing_values\n\n\ndef test_overlap() -> None:\n    assert merge_dicts_summing_values({'a': 1, 'b': 2}, {'b': 3, 'c': 4}) == {'a': 1, 'b': 5, 'c': 4}\n\n\ndef test_disjoint() -> None:\n    assert merge_dicts_summing_values({'x': 1}, {'y': 2}) == {'x': 1, 'y': 2}\n",
            "from mds import merge_dicts_summing_values\n\n\ndef test_empty_b() -> None:\n    assert merge_dicts_summing_values({'a': 5}, {}) == {'a': 5}\n\n\ndef test_empty_a() -> None:\n    assert merge_dicts_summing_values({}, {'z': 7}) == {'z': 7}\n\n\ndef test_negs() -> None:\n    assert merge_dicts_summing_values({'a': 2}, {'a': -2}) == {'a': 0}\n",
        ),
        _p(
            "invert_dict",
            "inv",
            "def invert_dict(d: dict[str, int]) -> dict[int, str]",
            "return a new dict mapping each value back to its key; values in d are assumed unique.",
            "from inv import invert_dict\n\n\ndef test_basic() -> None:\n    assert invert_dict({'a': 1, 'b': 2}) == {1: 'a', 2: 'b'}\n\n\ndef test_empty() -> None:\n    assert invert_dict({}) == {}\n",
            "from inv import invert_dict\n\n\ndef test_single() -> None:\n    assert invert_dict({'x': 9}) == {9: 'x'}\n\n\ndef test_three() -> None:\n    assert invert_dict({'p': 10, 'q': 20, 'r': 30}) == {10: 'p', 20: 'q', 30: 'r'}\n\n\ndef test_neg_val() -> None:\n    assert invert_dict({'n': -1}) == {-1: 'n'}\n",
        ),
        _p(
            "group_by_parity",
            "gbp",
            "def group_by_parity(xs: list[int]) -> dict[str, list[int]]",
            "return {'even': [...], 'odd': [...]} partitioning xs by parity, preserving order; both keys always present.",
            "from gbp import group_by_parity\n\n\ndef test_basic() -> None:\n    assert group_by_parity([1, 2, 3, 4]) == {'even': [2, 4], 'odd': [1, 3]}\n\n\ndef test_all_even() -> None:\n    assert group_by_parity([2, 4]) == {'even': [2, 4], 'odd': []}\n",
            "from gbp import group_by_parity\n\n\ndef test_empty() -> None:\n    assert group_by_parity([]) == {'even': [], 'odd': []}\n\n\ndef test_negs() -> None:\n    assert group_by_parity([-3, -4, 0]) == {'even': [-4, 0], 'odd': [-3]}\n\n\ndef test_order() -> None:\n    assert group_by_parity([5, 2, 7]) == {'even': [2], 'odd': [5, 7]}\n",
        ),
        _p(
            "intersection_preserve_order",
            "ipo",
            "def intersection_preserve_order(xs: list[int], ys: list[int]) -> list[int]",
            "return values of xs that also appear in ys, in xs order, with duplicates removed.",
            "from ipo import intersection_preserve_order\n\n\ndef test_basic() -> None:\n    assert intersection_preserve_order([1, 2, 3, 4], [2, 4, 5]) == [2, 4]\n\n\ndef test_dedup() -> None:\n    assert intersection_preserve_order([1, 1, 2], [1, 2]) == [1, 2]\n",
            "from ipo import intersection_preserve_order\n\n\ndef test_none() -> None:\n    assert intersection_preserve_order([1, 2], [3, 4]) == []\n\n\ndef test_order() -> None:\n    assert intersection_preserve_order([5, 3, 1], [1, 3]) == [3, 1]\n\n\ndef test_empty() -> None:\n    assert intersection_preserve_order([], [1, 2]) == []\n",
        ),
        _p(
            "pairwise_sums",
            "pws",
            "def pairwise_sums(xs: list[int]) -> list[int]",
            "return the sums of each adjacent pair: out[i] = xs[i] + xs[i+1]; lists of length <2 yield [].",
            "from pws import pairwise_sums\n\n\ndef test_basic() -> None:\n    assert pairwise_sums([1, 2, 3, 4]) == [3, 5, 7]\n\n\ndef test_pair() -> None:\n    assert pairwise_sums([10, 20]) == [30]\n",
            "from pws import pairwise_sums\n\n\ndef test_single() -> None:\n    assert pairwise_sums([5]) == []\n\n\ndef test_empty() -> None:\n    assert pairwise_sums([]) == []\n\n\ndef test_negs() -> None:\n    assert pairwise_sums([-1, 1, -1]) == [0, 0]\n",
        ),
        _p(
            "cumulative_sum",
            "cs",
            "def cumulative_sum(xs: list[int]) -> list[int]",
            "return the running totals: out[i] = sum(xs[0..i]); empty input yields empty output.",
            "from cs import cumulative_sum\n\n\ndef test_basic() -> None:\n    assert cumulative_sum([1, 2, 3, 4]) == [1, 3, 6, 10]\n\n\ndef test_single() -> None:\n    assert cumulative_sum([5]) == [5]\n",
            "from cs import cumulative_sum\n\n\ndef test_empty() -> None:\n    assert cumulative_sum([]) == []\n\n\ndef test_negs() -> None:\n    assert cumulative_sum([3, -1, -1]) == [3, 2, 1]\n\n\ndef test_zeros() -> None:\n    assert cumulative_sum([0, 0, 5]) == [0, 0, 5]\n",
        ),
        _p(
            "second_largest",
            "sl",
            "def second_largest(xs: list[int]) -> int",
            "return the second largest distinct value in xs; xs has at least two distinct values.",
            "from sl import second_largest\n\n\ndef test_basic() -> None:\n    assert second_largest([3, 1, 4, 1, 5]) == 4\n\n\ndef test_dups() -> None:\n    assert second_largest([5, 5, 3]) == 3\n",
            "from sl import second_largest\n\n\ndef test_two() -> None:\n    assert second_largest([1, 2]) == 1\n\n\ndef test_negs() -> None:\n    assert second_largest([-1, -2, -3]) == -2\n\n\ndef test_mixed() -> None:\n    assert second_largest([10, 8, 10, 9]) == 9\n",
        ),
    ]

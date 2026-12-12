# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The bank's first ten problems: run-length, durations, words, brackets, search, counting."""

from research.assay.coding import CodingProblem
from research.assay.coding_problems.problem import make_problem as _p


def opening_problems() -> list[CodingProblem]:
    return [
        _p(
            "rle",
            "rle",
            "def run_length_encode(s: str) -> list[tuple[str, int]]",
            "run-length encode: consecutive equal chars grouped as (char, count), in order.",
            "from rle import run_length_encode\n\n\n"
            "def test_a() -> None:\n    assert run_length_encode('aaabbc') == [('a', 3), ('b', 2), ('c', 1)]\n\n\n"
            "def test_empty() -> None:\n    assert run_length_encode('') == []\n",
            "from rle import run_length_encode\n\n\n"
            "def test_mixed() -> None:\n    assert run_length_encode('xxyz') == [('x', 2), ('y', 1), ('z', 1)]\n\n\n"
            "def test_single() -> None:\n    assert run_length_encode('q') == [('q', 1)]\n\n\n"
            "def test_pair() -> None:\n    assert run_length_encode('zz') == [('z', 2)]\n",
        ),
        _p(
            "duration",
            "duration",
            "def parse_duration(s: str) -> int",
            "parse a duration like '1h30m' into total seconds (h=3600, m=60, s=1; components combine).",
            "from duration import parse_duration\n\n\n"
            "def test_hm() -> None:\n    assert parse_duration('1h30m') == 5400\n\n\n"
            "def test_s() -> None:\n    assert parse_duration('45s') == 45\n",
            "from duration import parse_duration\n\n\n"
            "def test_h() -> None:\n    assert parse_duration('2h') == 7200\n\n\n"
            "def test_m() -> None:\n    assert parse_duration('90m') == 5400\n\n\n"
            "def test_hms() -> None:\n    assert parse_duration('3h15m') == 11700\n",
        ),
        _p(
            "reverse_words",
            "rw",
            "def reverse_words(s: str) -> str",
            "reverse the order of whitespace-separated words, joined by single spaces.",
            "from rw import reverse_words\n\n\n"
            "def test_two() -> None:\n    assert reverse_words('hello world') == 'world hello'\n\n\n"
            "def test_three() -> None:\n    assert reverse_words('a b c') == 'c b a'\n",
            "from rw import reverse_words\n\n\n"
            "def test_long() -> None:\n    assert reverse_words('one two three') == 'three two one'\n\n\n"
            "def test_one() -> None:\n    assert reverse_words('x') == 'x'\n\n\n"
            "def test_pair() -> None:\n    assert reverse_words('foo bar') == 'bar foo'\n",
        ),
        _p(
            "balanced",
            "bal",
            "def is_balanced(s: str) -> bool",
            "True iff (), [], {} are balanced and correctly nested; ignore other chars.",
            "from bal import is_balanced\n\n\n"
            "def test_ok() -> None:\n    assert is_balanced('(a[b]{c})') is True\n\n\n"
            "def test_bad() -> None:\n    assert is_balanced('(]') is False\n",
            "from bal import is_balanced\n\n\n"
            "def test_simple() -> None:\n    assert is_balanced('[]') is True\n\n\n"
            "def test_crossed() -> None:\n    assert is_balanced('([)]') is False\n\n\n"
            "def test_unclosed() -> None:\n    assert is_balanced('(((') is False\n\n\n"
            "def test_empty() -> None:\n    assert is_balanced('') is True\n",
        ),
        _p(
            "two_sum",
            "ts",
            "def two_sum(nums: list[int], target: int) -> tuple[int, int]",
            "return the indices (i, j) of the first pair summing to target (i<j); (-1, -1) if none.",
            "from ts import two_sum\n\n\n"
            "def test_basic() -> None:\n    assert two_sum([2, 7, 11], 9) == (0, 1)\n\n\n"
            "def test_dup() -> None:\n    assert two_sum([3, 3], 6) == (0, 1)\n",
            "from ts import two_sum\n\n\n"
            "def test_end() -> None:\n    assert two_sum([1, 2, 3, 4], 7) == (2, 3)\n\n\n"
            "def test_first() -> None:\n    assert two_sum([5, 1], 6) == (0, 1)\n\n\n"
            "def test_mid() -> None:\n    assert two_sum([0, 4, 3], 7) == (1, 2)\n",
        ),
        _p(
            "roman",
            "rom",
            "def roman_to_int(s: str) -> int",
            "convert a Roman numeral string to its integer value (subtractive notation).",
            "from rom import roman_to_int\n\n\n"
            "def test_iii() -> None:\n    assert roman_to_int('III') == 3\n\n\n"
            "def test_iv() -> None:\n    assert roman_to_int('IV') == 4\n",
            "from rom import roman_to_int\n\n\n"
            "def test_ix() -> None:\n    assert roman_to_int('IX') == 9\n\n\n"
            "def test_lviii() -> None:\n    assert roman_to_int('LVIII') == 58\n\n\n"
            "def test_big() -> None:\n    assert roman_to_int('MCMXCIV') == 1994\n",
        ),
        _p(
            "fizzbuzz",
            "fb",
            "def fizzbuzz(n: int) -> list[str]",
            "1..n as strings; multiples of 3 -> 'Fizz', of 5 -> 'Buzz', of both -> 'FizzBuzz'.",
            "from fb import fizzbuzz\n\n\n"
            "def test_three() -> None:\n    assert fizzbuzz(3) == ['1', '2', 'Fizz']\n\n\n"
            "def test_five() -> None:\n    assert fizzbuzz(5) == ['1', '2', 'Fizz', '4', 'Buzz']\n",
            "from fb import fizzbuzz\n\n\n"
            "def test_one() -> None:\n    assert fizzbuzz(1) == ['1']\n\n\n"
            "def test_fifteen() -> None:\n    assert fizzbuzz(15)[-1] == 'FizzBuzz'\n\n\n"
            "def test_six() -> None:\n    assert fizzbuzz(6) == ['1', '2', 'Fizz', '4', 'Buzz', 'Fizz']\n",
        ),
        _p(
            "caesar",
            "caes",
            "def caesar(s: str, shift: int) -> str",
            "shift lowercase letters by `shift` (wrapping a..z); leave other characters unchanged.",
            "from caes import caesar\n\n\n"
            "def test_abc() -> None:\n    assert caesar('abc', 1) == 'bcd'\n\n\n"
            "def test_wrap() -> None:\n    assert caesar('xyz', 3) == 'abc'\n",
            "from caes import caesar\n\n\n"
            "def test_word() -> None:\n    assert caesar('hello', 1) == 'ifmmp'\n\n\n"
            "def test_a() -> None:\n    assert caesar('a', 25) == 'z'\n\n\n"
            "def test_z() -> None:\n    assert caesar('z', 1) == 'a'\n",
        ),
        _p(
            "bsearch",
            "bs",
            "def binary_search(xs: list[int], target: int) -> int",
            "return the index of target in the sorted list xs, or -1 if absent.",
            "from bs import binary_search\n\n\n"
            "def test_found() -> None:\n    assert binary_search([1, 3, 5, 7], 5) == 2\n\n\n"
            "def test_absent() -> None:\n    assert binary_search([1, 3, 5, 7], 4) == -1\n",
            "from bs import binary_search\n\n\n"
            "def test_first() -> None:\n    assert binary_search([1, 2, 3], 1) == 0\n\n\n"
            "def test_last() -> None:\n    assert binary_search([1, 2, 3], 3) == 2\n\n\n"
            "def test_empty() -> None:\n    assert binary_search([], 1) == -1\n\n\n"
            "def test_mid() -> None:\n    assert binary_search([2, 4, 6, 8, 10], 8) == 3\n",
        ),
        _p(
            "word_count",
            "wc",
            "def word_count(s: str) -> dict[str, int]",
            "count occurrences of each whitespace-separated word; empty string -> empty dict.",
            "from wc import word_count\n\n\n"
            "def test_repeat() -> None:\n    assert word_count('a b a') == {'a': 2, 'b': 1}\n\n\n"
            "def test_empty() -> None:\n    assert word_count('') == {}\n",
            "from wc import word_count\n\n\n"
            "def test_distinct() -> None:\n    assert word_count('x y z') == {'x': 1, 'y': 1, 'z': 1}\n\n\n"
            "def test_triple() -> None:\n    assert word_count('foo foo foo') == {'foo': 3}\n\n\n"
            "def test_one() -> None:\n    assert word_count('one') == {'one': 1}\n",
        ),
    ]

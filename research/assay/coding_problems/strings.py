# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The bank's string problems: palindromes, anagrams, prefixes, case, frequency."""

from research.assay.coding import CodingProblem
from research.assay.coding_problems.problem import make_problem as _p


def string_problems() -> list[CodingProblem]:
    return [
        # ── strings ──
        _p(
            "pal",
            "pal",
            "def is_palindrome(s: str) -> bool",
            "True iff s reads the same forwards and backwards considering only alphanumeric chars, case-insensitive.",
            "from pal import is_palindrome\n\n\ndef test_phrase() -> None:\n    assert is_palindrome('A man, a plan, a canal: Panama') is True\n\n\ndef test_no() -> None:\n    assert is_palindrome('hello') is False\n",
            "from pal import is_palindrome\n\n\ndef test_simple() -> None:\n    assert is_palindrome('racecar') is True\n\n\ndef test_cat() -> None:\n    assert is_palindrome('Was it a car or a cat I saw?') is True\n\n\ndef test_two() -> None:\n    assert is_palindrome('ab') is False\n\n\ndef test_empty() -> None:\n    assert is_palindrome('') is True\n",
        ),
        _p(
            "anagram",
            "anagram",
            "def are_anagrams(a: str, b: str) -> bool",
            "True iff a and b are anagrams, ignoring case and whitespace.",
            "from anagram import are_anagrams\n\n\ndef test_yes() -> None:\n    assert are_anagrams('listen', 'silent') is True\n\n\ndef test_no() -> None:\n    assert are_anagrams('foo', 'bar') is False\n",
            "from anagram import are_anagrams\n\n\ndef test_phrase() -> None:\n    assert are_anagrams('Dormitory', 'Dirty Room') is True\n\n\ndef test_len() -> None:\n    assert are_anagrams('a', 'aa') is False\n\n\ndef test_tales() -> None:\n    assert are_anagrams('rail safety', 'fairy tales') is True\n",
        ),
        _p(
            "vowels",
            "vowels",
            "def count_vowels(s: str) -> int",
            "count the vowels (a, e, i, o, u) in s, case-insensitive.",
            "from vowels import count_vowels\n\n\ndef test_word() -> None:\n    assert count_vowels('hello') == 2\n\n\ndef test_none() -> None:\n    assert count_vowels('xyz') == 0\n",
            "from vowels import count_vowels\n\n\ndef test_all() -> None:\n    assert count_vowels('AEIOU') == 5\n\n\ndef test_mixed() -> None:\n    assert count_vowels('Programming') == 3\n\n\ndef test_empty() -> None:\n    assert count_vowels('') == 0\n",
        ),
        _p(
            "lcp",
            "lcp",
            "def longest_common_prefix(strs: list[str]) -> str",
            "return the longest common prefix of all strings; '' if none or list empty.",
            "from lcp import longest_common_prefix\n\n\ndef test_flow() -> None:\n    assert longest_common_prefix(['flower', 'flow', 'flight']) == 'fl'\n\n\ndef test_none() -> None:\n    assert longest_common_prefix(['dog', 'cat']) == ''\n",
            "from lcp import longest_common_prefix\n\n\ndef test_inter() -> None:\n    assert longest_common_prefix(['interspecies', 'interstellar', 'interstate']) == 'inters'\n\n\ndef test_one() -> None:\n    assert longest_common_prefix(['abc']) == 'abc'\n\n\ndef test_empty() -> None:\n    assert longest_common_prefix([]) == ''\n\n\ndef test_short() -> None:\n    assert longest_common_prefix(['a', 'ab']) == 'a'\n",
        ),
        _p(
            "occur",
            "occur",
            "def count_occurrences(s: str, sub: str) -> int",
            "count non-overlapping occurrences of sub in s.",
            "from occur import count_occurrences\n\n\ndef test_banana() -> None:\n    assert count_occurrences('banana', 'a') == 3\n\n\ndef test_overlap() -> None:\n    assert count_occurrences('aaaa', 'aa') == 2\n",
            "from occur import count_occurrences\n\n\ndef test_o() -> None:\n    assert count_occurrences('hello world', 'o') == 2\n\n\ndef test_abc() -> None:\n    assert count_occurrences('abcabc', 'abc') == 2\n\n\ndef test_ss() -> None:\n    assert count_occurrences('mississippi', 'ss') == 2\n\n\ndef test_absent() -> None:\n    assert count_occurrences('xyz', 'a') == 0\n",
        ),
        _p(
            "dedup",
            "dedup",
            "def remove_duplicate_chars(s: str) -> str",
            "remove duplicate characters, keeping the first occurrence of each in order.",
            "from dedup import remove_duplicate_chars\n\n\ndef test_banana() -> None:\n    assert remove_duplicate_chars('banana') == 'ban'\n\n\ndef test_clean() -> None:\n    assert remove_duplicate_chars('abc') == 'abc'\n",
            "from dedup import remove_duplicate_chars\n\n\ndef test_pairs() -> None:\n    assert remove_duplicate_chars('aabbcc') == 'abc'\n\n\ndef test_miss() -> None:\n    assert remove_duplicate_chars('mississippi') == 'misp'\n\n\ndef test_empty() -> None:\n    assert remove_duplicate_chars('') == ''\n\n\ndef test_case() -> None:\n    assert remove_duplicate_chars('aAaA') == 'aA'\n",
        ),
        _p(
            "snake",
            "snake",
            "def to_snake_case(s: str) -> str",
            "convert camelCase/PascalCase to snake_case: lowercase each uppercase letter, prefixing '_' unless at index 0.",
            "from snake import to_snake_case\n\n\ndef test_camel() -> None:\n    assert to_snake_case('camelCase') == 'camel_case'\n\n\ndef test_hello() -> None:\n    assert to_snake_case('helloWorld') == 'hello_world'\n",
            "from snake import to_snake_case\n\n\ndef test_pascal() -> None:\n    assert to_snake_case('PascalCase') == 'pascal_case'\n\n\ndef test_three() -> None:\n    assert to_snake_case('myVariableName') == 'my_variable_name'\n\n\ndef test_plain() -> None:\n    assert to_snake_case('word') == 'word'\n",
        ),
        _p(
            "capwords",
            "capwords",
            "def capitalize_words(s: str) -> str",
            "title-case each whitespace-separated word (first letter upper, rest lower), joined by single spaces.",
            "from capwords import capitalize_words\n\n\ndef test_two() -> None:\n    assert capitalize_words('hello world') == 'Hello World'\n\n\ndef test_mixed() -> None:\n    assert capitalize_words('the QUICK fox') == 'The Quick Fox'\n",
            "from capwords import capitalize_words\n\n\ndef test_singles() -> None:\n    assert capitalize_words('a b c') == 'A B C'\n\n\ndef test_upper() -> None:\n    assert capitalize_words('PYTHON programming') == 'Python Programming'\n\n\ndef test_one() -> None:\n    assert capitalize_words('single') == 'Single'\n",
        ),
        _p(
            "freq",
            "freq",
            "def char_frequency_sorted(s: str) -> list[tuple[str, int]]",
            "character frequencies as (char, count), sorted by count descending then char ascending.",
            "from freq import char_frequency_sorted\n\n\ndef test_basic() -> None:\n    assert char_frequency_sorted('aaabb') == [('a', 3), ('b', 2)]\n\n\ndef test_tie() -> None:\n    assert char_frequency_sorted('abc') == [('a', 1), ('b', 1), ('c', 1)]\n",
            "from freq import char_frequency_sorted\n\n\ndef test_banana() -> None:\n    assert char_frequency_sorted('banana') == [('a', 3), ('n', 2), ('b', 1)]\n\n\ndef test_single() -> None:\n    assert char_frequency_sorted('zzz') == [('z', 3)]\n\n\ndef test_empty() -> None:\n    assert char_frequency_sorted('') == []\n\n\ndef test_order() -> None:\n    assert char_frequency_sorted('cba') == [('a', 1), ('b', 1), ('c', 1)]\n",
        ),
        _p(
            "firstuniq",
            "firstuniq",
            "def first_unique_char(s: str) -> int",
            "index of the first non-repeating character in s, or -1 if none.",
            "from firstuniq import first_unique_char\n\n\ndef test_first() -> None:\n    assert first_unique_char('leetcode') == 0\n\n\ndef test_none() -> None:\n    assert first_unique_char('aabb') == -1\n",
            "from firstuniq import first_unique_char\n\n\ndef test_mid() -> None:\n    assert first_unique_char('loveleetcode') == 2\n\n\ndef test_last() -> None:\n    assert first_unique_char('aabbc') == 4\n\n\ndef test_empty() -> None:\n    assert first_unique_char('') == -1\n\n\ndef test_one() -> None:\n    assert first_unique_char('x') == 0\n",
        ),
        _p(
            "strippunc",
            "strippunc",
            "def strip_punctuation(s: str) -> str",
            "remove all ASCII punctuation characters (string.punctuation), keeping everything else.",
            "from strippunc import strip_punctuation\n\n\ndef test_comma() -> None:\n    assert strip_punctuation('hello, world!') == 'hello world'\n\n\ndef test_dots() -> None:\n    assert strip_punctuation('a.b.c') == 'abc'\n",
            "from strippunc import strip_punctuation\n\n\ndef test_apos() -> None:\n    assert strip_punctuation(\"it's a test.\") == 'its a test'\n\n\ndef test_only() -> None:\n    assert strip_punctuation('!!!') == ''\n\n\ndef test_dash() -> None:\n    assert strip_punctuation('no-punct here') == 'nopunct here'\n\n\ndef test_digits() -> None:\n    assert strip_punctuation('123') == '123'\n",
        ),
        _p(
            "mostchar",
            "mostchar",
            "def most_common_char(s: str) -> str",
            "the most frequent character; on ties the one appearing earliest; '' for empty input.",
            "from mostchar import most_common_char\n\n\ndef test_b() -> None:\n    assert most_common_char('aabbbc') == 'b'\n\n\ndef test_first() -> None:\n    assert most_common_char('xyz') == 'x'\n",
            "from mostchar import most_common_char\n\n\ndef test_tie() -> None:\n    assert most_common_char('mississippi') == 'i'\n\n\ndef test_all() -> None:\n    assert most_common_char('aaa') == 'a'\n\n\ndef test_empty() -> None:\n    assert most_common_char('') == ''\n\n\ndef test_early() -> None:\n    assert most_common_char('abcabc') == 'a'\n",
        ),
    ]

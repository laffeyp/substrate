# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The bank's parsing and encoding problems: radix, CSV, IPv4, ranges, rot13."""

from research.assay.coding import CodingProblem
from research.assay.coding_problems.problem import make_problem as _p


def parsing_problems() -> list[CodingProblem]:
    return [
        # ── parsing / encoding ──
        _p(
            "binary_to_int",
            "b2i",
            "def binary_to_int(s: str) -> int",
            "the integer value of a binary string of '0'/'1' digits; binary_to_int('101') == 5, binary_to_int('0') == 0.",
            "from b2i import binary_to_int\n\n\ndef test_five() -> None:\n    assert binary_to_int('101') == 5\n\n\ndef test_zero() -> None:\n    assert binary_to_int('0') == 0\n",
            "from b2i import binary_to_int\n\n\ndef test_one() -> None:\n    assert binary_to_int('1') == 1\n\n\ndef test_fifteen() -> None:\n    assert binary_to_int('1111') == 15\n\n\ndef test_sixteen() -> None:\n    assert binary_to_int('10000') == 16\n",
        ),
        _p(
            "int_to_hex",
            "i2h",
            "def int_to_hex(n: int) -> str",
            "the lowercase hexadecimal representation of a non-negative int, no '0x' prefix; int_to_hex(0) == '0'.",
            "from i2h import int_to_hex\n\n\ndef test_ff() -> None:\n    assert int_to_hex(255) == 'ff'\n\n\ndef test_zero() -> None:\n    assert int_to_hex(0) == '0'\n",
            "from i2h import int_to_hex\n\n\ndef test_ten() -> None:\n    assert int_to_hex(16) == '10'\n\n\ndef test_fff() -> None:\n    assert int_to_hex(4095) == 'fff'\n\n\ndef test_one() -> None:\n    assert int_to_hex(1) == '1'\n",
        ),
        _p(
            "parse_key_values",
            "pkv",
            "def parse_key_values(s: str) -> dict[str, str]",
            "parse ';'-separated 'key=value' pairs into a dict; split each pair on its first '='; empty string -> {}.",
            "from pkv import parse_key_values\n\n\ndef test_two() -> None:\n    assert parse_key_values('a=1;b=2') == {'a': '1', 'b': '2'}\n\n\ndef test_one() -> None:\n    assert parse_key_values('name=bob') == {'name': 'bob'}\n",
            "from pkv import parse_key_values\n\n\ndef test_empty() -> None:\n    assert parse_key_values('') == {}\n\n\ndef test_value_eq() -> None:\n    assert parse_key_values('k=v=w') == {'k': 'v=w'}\n\n\ndef test_three() -> None:\n    assert parse_key_values('a=1;b=2;c=3') == {'a': '1', 'b': '2', 'c': '3'}\n",
        ),
        _p(
            "is_valid_ipv4",
            "ipv4",
            "def is_valid_ipv4(s: str) -> bool",
            "True iff s is a dotted IPv4 address: four decimal octets (digits only) each in 0..255 with no leading zeros.",
            "from ipv4 import is_valid_ipv4\n\n\ndef test_ok() -> None:\n    assert is_valid_ipv4('192.168.0.1') is True\n\n\ndef test_over() -> None:\n    assert is_valid_ipv4('256.1.1.1') is False\n",
            "from ipv4 import is_valid_ipv4\n\n\ndef test_zeros() -> None:\n    assert is_valid_ipv4('0.0.0.0') is True\n\n\ndef test_leading_zero() -> None:\n    assert is_valid_ipv4('01.1.1.1') is False\n\n\ndef test_three_parts() -> None:\n    assert is_valid_ipv4('1.2.3') is False\n\n\ndef test_max() -> None:\n    assert is_valid_ipv4('255.255.255.255') is True\n",
        ),
        _p(
            "parse_csv_line",
            "csvln",
            "def parse_csv_line(line: str) -> list[str]",
            "split one CSV line into fields on commas; a double-quoted field may contain commas; a doubled quote inside is a literal quote.",
            "from csvln import parse_csv_line\n\n\ndef test_plain() -> None:\n    assert parse_csv_line('a,b,c') == ['a', 'b', 'c']\n\n\ndef test_quoted_comma() -> None:\n    assert parse_csv_line('\"x,y\",z') == ['x,y', 'z']\n",
            "from csvln import parse_csv_line\n\n\ndef test_escaped_quote() -> None:\n    assert parse_csv_line('\"a\"\"b\",c') == ['a\"b', 'c']\n\n\ndef test_empty_fields() -> None:\n    assert parse_csv_line('a,,b') == ['a', '', 'b']\n\n\ndef test_single_quoted() -> None:\n    assert parse_csv_line('\"hi\"') == ['hi']\n\n\ndef test_inner() -> None:\n    assert parse_csv_line('1,\"2,3\",4') == ['1', '2,3', '4']\n",
        ),
        _p(
            "to_pig_latin",
            "pig",
            "def to_pig_latin(word: str) -> str",
            "pig-latin one lowercase word: vowel-start -> append 'way'; else move leading consonants to the end and append 'ay'.",
            "from pig import to_pig_latin\n\n\ndef test_pig() -> None:\n    assert to_pig_latin('pig') == 'igpay'\n\n\ndef test_apple() -> None:\n    assert to_pig_latin('apple') == 'appleway'\n",
            "from pig import to_pig_latin\n\n\ndef test_string() -> None:\n    assert to_pig_latin('string') == 'ingstray'\n\n\ndef test_trash() -> None:\n    assert to_pig_latin('trash') == 'ashtray'\n\n\ndef test_egg() -> None:\n    assert to_pig_latin('egg') == 'eggway'\n",
        ),
        _p(
            "count_words_per_line",
            "cwpl",
            "def count_words_per_line(s: str) -> list[int]",
            "split s into lines on newline and return the count of whitespace-separated words on each line; '' -> [0].",
            "from cwpl import count_words_per_line\n\n\ndef test_two_lines() -> None:\n    assert count_words_per_line('a b\\nc') == [2, 1]\n\n\ndef test_single() -> None:\n    assert count_words_per_line('one') == [1]\n",
            "from cwpl import count_words_per_line\n\n\ndef test_blank_line() -> None:\n    assert count_words_per_line('a b c\\n\\nd') == [3, 0, 1]\n\n\ndef test_empty() -> None:\n    assert count_words_per_line('') == [0]\n\n\ndef test_three() -> None:\n    assert count_words_per_line('x\\ny z\\nw') == [1, 2, 1]\n",
        ),
        _p(
            "parse_range",
            "prange",
            "def parse_range(s: str) -> list[int]",
            "expand a comma-separated range spec into a list of ints, in order; each token is an int or 'a-b' (inclusive).",
            "from prange import parse_range\n\n\ndef test_mixed() -> None:\n    assert parse_range('1-3,5') == [1, 2, 3, 5]\n\n\ndef test_single() -> None:\n    assert parse_range('5') == [5]\n",
            "from prange import parse_range\n\n\ndef test_two_ranges() -> None:\n    assert parse_range('1-3,7-8') == [1, 2, 3, 7, 8]\n\n\ndef test_singles() -> None:\n    assert parse_range('2,4,6') == [2, 4, 6]\n\n\ndef test_one_range() -> None:\n    assert parse_range('10-12') == [10, 11, 12]\n",
        ),
        _p(
            "rot13",
            "rot13",
            "def rot13(s: str) -> str",
            "apply ROT13 to ASCII letters (rotate 13, preserving case); leave other characters unchanged.",
            "from rot13 import rot13\n\n\ndef test_hello() -> None:\n    assert rot13('hello') == 'uryyb'\n\n\ndef test_abc() -> None:\n    assert rot13('abc') == 'nop'\n",
            "from rot13 import rot13\n\n\ndef test_roundtrip() -> None:\n    assert rot13(rot13('Substrate')) == 'Substrate'\n\n\ndef test_mixed() -> None:\n    assert rot13('Hello, World!') == 'Uryyb, Jbeyq!'\n\n\ndef test_upper() -> None:\n    assert rot13('ABC') == 'NOP'\n",
        ),
        _p(
            "normalize_whitespace",
            "nws",
            "def normalize_whitespace(s: str) -> str",
            "collapse every run of whitespace to a single space and strip leading/trailing whitespace.",
            "from nws import normalize_whitespace\n\n\ndef test_runs() -> None:\n    assert normalize_whitespace('  a   b ') == 'a b'\n\n\ndef test_clean() -> None:\n    assert normalize_whitespace('x y') == 'x y'\n",
            "from nws import normalize_whitespace\n\n\ndef test_tabs() -> None:\n    assert normalize_whitespace('a\\t\\tb\\nc') == 'a b c'\n\n\ndef test_empty() -> None:\n    assert normalize_whitespace('   ') == ''\n\n\ndef test_single() -> None:\n    assert normalize_whitespace('word') == 'word'\n",
        ),
        _p(
            "extract_numbers",
            "extnum",
            "def extract_numbers(s: str) -> list[int]",
            "return every maximal run of decimal digits in s, parsed as ints, in order; no digits -> [].",
            "from extnum import extract_numbers\n\n\ndef test_mixed() -> None:\n    assert extract_numbers('a1b22') == [1, 22]\n\n\ndef test_none() -> None:\n    assert extract_numbers('abc') == []\n",
            "from extnum import extract_numbers\n\n\ndef test_spaces() -> None:\n    assert extract_numbers('12 and 34') == [12, 34]\n\n\ndef test_empty() -> None:\n    assert extract_numbers('') == []\n\n\ndef test_leading() -> None:\n    assert extract_numbers('007x5') == [7, 5]\n",
        ),
        _p(
            "snake_to_camel",
            "s2c",
            "def snake_to_camel(s: str) -> str",
            "convert a lowercase snake_case identifier to camelCase: keep the first part, capitalize each later part.",
            "from s2c import snake_to_camel\n\n\ndef test_three() -> None:\n    assert snake_to_camel('foo_bar_baz') == 'fooBarBaz'\n\n\ndef test_single() -> None:\n    assert snake_to_camel('foo') == 'foo'\n",
            "from s2c import snake_to_camel\n\n\ndef test_two() -> None:\n    assert snake_to_camel('hello_world') == 'helloWorld'\n\n\ndef test_pair() -> None:\n    assert snake_to_camel('a_b') == 'aB'\n\n\ndef test_long() -> None:\n    assert snake_to_camel('my_var_name_here') == 'myVarNameHere'\n",
        ),
    ]

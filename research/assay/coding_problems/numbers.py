# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The bank's number problems: divisors, primes, digits, Fibonacci, bit counts."""

from research.assay.coding import CodingProblem
from research.assay.coding_problems.problem import make_problem as _p


def number_problems() -> list[CodingProblem]:
    return [
        # ── numbers (agent-authored, gate-verified) ──
        _p(
            "gcd",
            "gd",
            "def gcd(a: int, b: int) -> int",
            "greatest common divisor of two non-negative ints (gcd(a, 0) == a).",
            "from gd import gcd\n\n\ndef test_basic() -> None:\n    assert gcd(12, 8) == 4\n\n\n"
            "def test_zero() -> None:\n    assert gcd(5, 0) == 5\n",
            "from gd import gcd\n\n\ndef test_coprime() -> None:\n    assert gcd(7, 13) == 1\n\n\n"
            "def test_equal() -> None:\n    assert gcd(9, 9) == 9\n\n\n"
            "def test_mult() -> None:\n    assert gcd(100, 60) == 20\n",
        ),
        _p(
            "lcm",
            "lc",
            "def lcm(a: int, b: int) -> int",
            "least common multiple of two positive ints (a // gcd(a, b) * b).",
            "from lc import lcm\n\n\ndef test_basic() -> None:\n    assert lcm(4, 6) == 12\n\n\n"
            "def test_coprime() -> None:\n    assert lcm(3, 5) == 15\n",
            "from lc import lcm\n\n\ndef test_div() -> None:\n    assert lcm(2, 8) == 8\n\n\n"
            "def test_equal() -> None:\n    assert lcm(7, 7) == 7\n\n\n"
            "def test_big() -> None:\n    assert lcm(12, 18) == 36\n",
        ),
        _p(
            "is_prime",
            "pr",
            "def is_prime(n: int) -> bool",
            "True iff n is a prime number (n < 2 is not prime).",
            "from pr import is_prime\n\n\ndef test_prime() -> None:\n    assert is_prime(7) is True\n\n\n"
            "def test_one() -> None:\n    assert is_prime(1) is False\n",
            "from pr import is_prime\n\n\ndef test_two() -> None:\n    assert is_prime(2) is True\n\n\n"
            "def test_nine() -> None:\n    assert is_prime(9) is False\n\n\n"
            "def test_thirteen() -> None:\n    assert is_prime(13) is True\n\n\n"
            "def test_zero() -> None:\n    assert is_prime(0) is False\n",
        ),
        _p(
            "factorial",
            "fac",
            "def factorial(n: int) -> int",
            "factorial of a non-negative int n (factorial(0) == 1).",
            "from fac import factorial\n\n\ndef test_five() -> None:\n    assert factorial(5) == 120\n\n\n"
            "def test_zero() -> None:\n    assert factorial(0) == 1\n",
            "from fac import factorial\n\n\ndef test_one() -> None:\n    assert factorial(1) == 1\n\n\n"
            "def test_three() -> None:\n    assert factorial(3) == 6\n\n\n"
            "def test_six() -> None:\n    assert factorial(6) == 720\n",
        ),
        _p(
            "digit_sum",
            "ds",
            "def digit_sum(n: int) -> int",
            "sum of the decimal digits of a non-negative int (digit_sum(0) == 0).",
            "from ds import digit_sum\n\n\ndef test_basic() -> None:\n    assert digit_sum(123) == 6\n\n\n"
            "def test_zero() -> None:\n    assert digit_sum(0) == 0\n",
            "from ds import digit_sum\n\n\ndef test_nines() -> None:\n    assert digit_sum(99) == 18\n\n\n"
            "def test_thousand() -> None:\n    assert digit_sum(1000) == 1\n\n\n"
            "def test_mixed() -> None:\n    assert digit_sum(456) == 15\n",
        ),
        _p(
            "sum_of_divisors",
            "sd",
            "def sum_of_divisors(n: int) -> int",
            "sum of all positive divisors of n, including 1 and n itself.",
            "from sd import sum_of_divisors\n\n\ndef test_six() -> None:\n    assert sum_of_divisors(6) == 12\n\n\n"
            "def test_one() -> None:\n    assert sum_of_divisors(1) == 1\n",
            "from sd import sum_of_divisors\n\n\ndef test_twelve() -> None:\n    assert sum_of_divisors(12) == 28\n\n\n"
            "def test_prime() -> None:\n    assert sum_of_divisors(7) == 8\n\n\n"
            "def test_perfect() -> None:\n    assert sum_of_divisors(28) == 56\n",
        ),
        _p(
            "is_perfect",
            "pf",
            "def is_perfect(n: int) -> bool",
            "True iff n equals the sum of its proper divisors (e.g. 6 = 1+2+3).",
            "from pf import is_perfect\n\n\ndef test_six() -> None:\n    assert is_perfect(6) is True\n\n\n"
            "def test_eight() -> None:\n    assert is_perfect(8) is False\n",
            "from pf import is_perfect\n\n\ndef test_28() -> None:\n    assert is_perfect(28) is True\n\n\n"
            "def test_12() -> None:\n    assert is_perfect(12) is False\n\n\n"
            "def test_496() -> None:\n    assert is_perfect(496) is True\n\n\n"
            "def test_one() -> None:\n    assert is_perfect(1) is False\n",
        ),
        _p(
            "collatz_steps",
            "col",
            "def collatz_steps(n: int) -> int",
            "number of Collatz steps to reach 1 (even -> n//2, odd -> 3n+1); collatz_steps(1) == 0.",
            "from col import collatz_steps\n\n\ndef test_one() -> None:\n    assert collatz_steps(1) == 0\n\n\n"
            "def test_three() -> None:\n    assert collatz_steps(3) == 7\n",
            "from col import collatz_steps\n\n\ndef test_four() -> None:\n    assert collatz_steps(4) == 2\n\n\n"
            "def test_six() -> None:\n    assert collatz_steps(6) == 8\n\n\n"
            "def test_seven() -> None:\n    assert collatz_steps(7) == 16\n",
        ),
        _p(
            "nth_fibonacci",
            "fib",
            "def nth_fibonacci(n: int) -> int",
            "the nth Fibonacci number, 0-indexed (fib(0) == 0, fib(1) == 1).",
            "from fib import nth_fibonacci\n\n\ndef test_zero() -> None:\n    assert nth_fibonacci(0) == 0\n\n\n"
            "def test_seven() -> None:\n    assert nth_fibonacci(7) == 13\n",
            "from fib import nth_fibonacci\n\n\ndef test_one() -> None:\n    assert nth_fibonacci(1) == 1\n\n\n"
            "def test_ten() -> None:\n    assert nth_fibonacci(10) == 55\n\n\n"
            "def test_two() -> None:\n    assert nth_fibonacci(2) == 1\n\n\n"
            "def test_twelve() -> None:\n    assert nth_fibonacci(12) == 144\n",
        ),
        _p(
            "count_set_bits",
            "csb",
            "def count_set_bits(n: int) -> int",
            "number of 1-bits in the binary representation of a non-negative int.",
            "from csb import count_set_bits\n\n\ndef test_seven() -> None:\n    assert count_set_bits(7) == 3\n\n\n"
            "def test_zero() -> None:\n    assert count_set_bits(0) == 0\n",
            "from csb import count_set_bits\n\n\ndef test_eight() -> None:\n    assert count_set_bits(8) == 1\n\n\n"
            "def test_255() -> None:\n    assert count_set_bits(255) == 8\n\n\n"
            "def test_1023() -> None:\n    assert count_set_bits(1023) == 10\n",
        ),
        _p(
            "reverse_integer",
            "ri",
            "def reverse_integer(n: int) -> int",
            "reverse the decimal digits of n, preserving sign (reverse_integer(-120) == -21).",
            "from ri import reverse_integer\n\n\ndef test_basic() -> None:\n    assert reverse_integer(123) == 321\n\n\n"
            "def test_neg() -> None:\n    assert reverse_integer(-45) == -54\n",
            "from ri import reverse_integer\n\n\ndef test_trailing() -> None:\n    assert reverse_integer(100) == 1\n\n\n"
            "def test_single() -> None:\n    assert reverse_integer(7) == 7\n\n\n"
            "def test_neg_trailing() -> None:\n    assert reverse_integer(-120) == -21\n\n\n"
            "def test_zero() -> None:\n    assert reverse_integer(0) == 0\n",
        ),
        _p(
            "is_armstrong",
            "arm",
            "def is_armstrong(n: int) -> bool",
            "True iff n equals the sum of its digits each raised to the digit-count power (e.g. 153).",
            "from arm import is_armstrong\n\n\ndef test_153() -> None:\n    assert is_armstrong(153) is True\n\n\n"
            "def test_ten() -> None:\n    assert is_armstrong(10) is False\n",
            "from arm import is_armstrong\n\n\ndef test_nine() -> None:\n    assert is_armstrong(9) is True\n\n\n"
            "def test_370() -> None:\n    assert is_armstrong(370) is True\n\n\n"
            "def test_100() -> None:\n    assert is_armstrong(100) is False\n\n\n"
            "def test_407() -> None:\n    assert is_armstrong(407) is True\n",
        ),
        _p(
            "sum_even",
            "se",
            "def sum_even(n: int) -> int",
            "sum of the even integers from 1 to n inclusive (sum_even(1) == 0).",
            "from se import sum_even\n\n\ndef test_ten() -> None:\n    assert sum_even(10) == 30\n\n\n"
            "def test_one() -> None:\n    assert sum_even(1) == 0\n",
            "from se import sum_even\n\n\ndef test_two() -> None:\n    assert sum_even(2) == 2\n\n\n"
            "def test_five() -> None:\n    assert sum_even(5) == 6\n\n\n"
            "def test_hundred() -> None:\n    assert sum_even(100) == 2550\n\n\n"
            "def test_zero() -> None:\n    assert sum_even(0) == 0\n",
        ),
    ]

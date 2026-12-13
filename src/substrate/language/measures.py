# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Form measures on one text (kind 1), each to its published definition.

Every function is pure. Lexical measures take the word tokens of substrate-text-1 (`text.words`),
in order. A function returns None when its input is shorter than the measure is defined for.
docs/language/measures.md names each measure's source and the reference implementation its
tests compare against.
"""

from __future__ import annotations

import gzip
import math
import re
import zlib
from collections import Counter
from collections.abc import Sequence
from functools import cache
from importlib import resources

from substrate.language.text import FormatCounts

ZLIB_LEVEL = 9

MIN_WORDS_MTLD = 100
MIN_WORDS_ENTROPY = 3200
MIN_WORDS_ZIPF = 3200
MIN_WORDS_HEAPS = 800
MIN_WORDS_LSM = 1600
MIN_SENTENCES_DFA = 400
MIN_OCCURRENCES_BURSTINESS = 20
MINIMUMS = {
    "mtld_words": MIN_WORDS_MTLD,
    "entropy_words": MIN_WORDS_ENTROPY,
    "zipf_words": MIN_WORDS_ZIPF,
    "heaps_words": MIN_WORDS_HEAPS,
    "lsm_words": MIN_WORDS_LSM,
    "dfa_sentences": MIN_SENTENCES_DFA,
    "burstiness_occurrences": MIN_OCCURRENCES_BURSTINESS,
}


def rhythm(sentence_lengths: Sequence[int]) -> dict[str, float | None]:
    n = len(sentence_lengths)
    if n == 0:
        return {"mean": None, "sd": None, "cv": None}
    mean = sum(sentence_lengths) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in sentence_lengths) / n)
    return {"mean": mean, "sd": sd, "cv": sd / mean if mean else None}


def ttr(words: Sequence[str]) -> float | None:
    return len(set(words)) / len(words) if words else None


def mattr(words: Sequence[str], window: int = 100) -> float | None:
    n = len(words)
    if n < window or window < 1:
        return None
    counts: Counter[str] = Counter(words[:window])
    total = len(counts)
    for i in range(window, n):
        out, new = words[i - window], words[i]
        counts[out] -= 1
        if counts[out] == 0:
            del counts[out]
        counts[new] += 1
        total += len(counts)
    return total / ((n - window + 1) * window)


def _mtld_pass(words: Sequence[str], threshold: float) -> float | None:
    factors = 0.0
    types: set[str] = set()
    count = 0
    ratio = 1.0
    for w in words:
        count += 1
        types.add(w)
        ratio = len(types) / count
        if ratio <= threshold:
            factors += 1
            types, count = set(), 0
    if count > 0:
        factors += (1 - ratio) / (1 - threshold)
    return len(words) / factors if factors > 0 else None


def mtld(words: Sequence[str], threshold: float = 0.72) -> float | None:
    if not words:
        return None
    forward = _mtld_pass(words, threshold)
    backward = _mtld_pass(list(reversed(words)), threshold)
    if forward is None or backward is None:
        return None
    return (forward + backward) / 2


def hdd(words: Sequence[str], draws: int = 42) -> float | None:
    n = len(words)
    if n < draws:
        return None
    total = 0.0
    for freq, types in Counter(Counter(words).values()).items():
        p0 = 1.0
        for i in range(draws):
            if n - freq - i <= 0:
                p0 = 0.0
                break
            p0 *= (n - freq - i) / (n - i)
        total += types * (1 - p0) / draws
    return total


def zipf(words: Sequence[str], xmin: int = 1) -> dict[str, float | None]:
    freqs = [f for f in Counter(words).values() if f >= xmin]
    if len(freqs) < 2:
        return {"alpha": None, "s": None, "xmin": float(xmin), "types": float(len(freqs))}
    denom = sum(math.log(f / (xmin - 0.5)) for f in freqs)
    alpha = 1 + len(freqs) / denom
    return {"alpha": alpha, "s": 1 / (alpha - 1), "xmin": float(xmin), "types": float(len(freqs))}


def _ols(xs: Sequence[float], ys: Sequence[float]) -> tuple[float, float]:
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sxx
    return slope, my - slope * mx


def heaps(words: Sequence[str], points: int = 20, start: int = 10) -> dict[str, float | None]:
    n = len(words)
    if n < start * 2:
        return {"beta": None, "k": None}
    marks = sorted(
        {
            round(math.exp(math.log(start) + i * (math.log(n) - math.log(start)) / (points - 1)))
            for i in range(points)
        }
    )
    seen: set[str] = set()
    vocab: dict[int, int] = {}
    want = set(marks)
    for i, w in enumerate(words, 1):
        seen.add(w)
        if i in want:
            vocab[i] = len(seen)
    xs = [math.log(m) for m in marks]
    ys = [math.log(vocab[m]) for m in marks]
    beta, intercept = _ols(xs, ys)
    return {"beta": beta, "k": math.exp(intercept)}


def entropy(words: Sequence[str]) -> float | None:
    n = len(words)
    if n == 0:
        return None
    return -sum((c / n) * math.log2(c / n) for c in Counter(words).values())


def compression_ratio(text: str, level: int = ZLIB_LEVEL) -> float | None:
    raw = text.encode("utf-8")
    return len(zlib.compress(raw, level)) / len(raw) if raw else None


def ngrams(runs: Sequence[Sequence[str]], n: int) -> list[tuple[str, ...]]:
    return [tuple(r[i : i + n]) for r in runs for i in range(len(r) - n + 1)]


def repeated_ngram_rate(runs: Sequence[Sequence[str]], n: int = 3) -> float | None:
    grams = ngrams(runs, n)
    if not grams:
        return None
    counts = Counter(grams)
    return sum(c for c in counts.values() if c > 1) / len(grams)


def burstiness(words: Sequence[str], min_occurrences: int = 5) -> dict[str, float | None]:
    positions: dict[str, list[int]] = {}
    for i, w in enumerate(words):
        positions.setdefault(w, []).append(i)
    values: list[float] = []
    for pos in positions.values():
        if len(pos) < max(min_occurrences, 3):
            continue
        gaps = [b - a for a, b in zip(pos, pos[1:], strict=False)]
        mean = sum(gaps) / len(gaps)
        sd = math.sqrt(sum((g - mean) ** 2 for g in gaps) / len(gaps))
        values.append((sd - mean) / (sd + mean))
    if not values:
        return {"mean": None, "words": 0.0}
    return {"mean": sum(values) / len(values), "words": float(len(values))}


def dfa_windows(n: int, low: int = 4, factor: float = 1.2) -> list[int]:
    out: list[int] = []
    size = float(low)
    while int(size) <= n // 4:
        if not out or int(size) != out[-1]:
            out.append(int(size))
        size *= factor
    return out


def dfa(series: Sequence[float], windows: Sequence[int] | None = None) -> float | None:
    n = len(series)
    sizes = list(windows) if windows is not None else dfa_windows(n)
    if len(sizes) < 2:
        return None
    mean = sum(series) / n
    profile: list[float] = []
    acc = 0.0
    for x in series:
        acc += x - mean
        profile.append(acc)
    logn: list[float] = []
    logf: list[float] = []
    for size in sizes:
        count = n // size
        if count < 1:
            continue
        sq = 0.0
        xs = list(range(size))
        for w in range(count):
            seg = profile[w * size : (w + 1) * size]
            slope, intercept = _ols(xs, seg) if size > 1 else (0.0, seg[0])
            sq += sum((y - (slope * x + intercept)) ** 2 for x, y in zip(xs, seg, strict=True))
        f = math.sqrt(sq / (count * size))
        if f > 0:
            logn.append(math.log(size))
            logf.append(math.log(f))
    if len(logn) < 2:
        return None
    return _ols(logn, logf)[0]


def format_rates(counts: FormatCounts, word_count: int) -> dict[str, float | None]:
    fields = (
        "headings",
        "list_items",
        "table_rows",
        "code_blocks",
        "code_spans",
        "bold_spans",
        "em_dashes",
        "exclamations",
        "questions",
        "urls",
    )
    if word_count == 0:
        return dict.fromkeys(fields)
    return {f: 1000 * getattr(counts, f) / word_count for f in fields}


@cache
def _cmu() -> dict[str, int]:
    path = resources.files("substrate.language").joinpath("lexicons", "syllables_cmudict.tsv.gz")
    out: dict[str, int] = {}
    for line in gzip.decompress(path.read_bytes()).decode("utf-8").splitlines():
        if line and not line.startswith("#"):
            word, n = line.split("\t")
            out[word] = int(n)
    return out


_VOWELS = re.compile(r"[aeiouy]+")


def syllables(word: str) -> int:
    known = _cmu().get(word)
    if known is not None:
        return known
    letters = re.sub(r"[^a-z]", "", word)
    if not letters:
        return 1
    count = len(_VOWELS.findall(letters))
    if letters.endswith("e") and not letters.endswith("le") and count > 1:
        count -= 1
    return max(count, 1)


def readability(words: Sequence[str], sentence_count: int) -> dict[str, float | None]:
    if not words or sentence_count == 0:
        return {"flesch_reading_ease": None, "flesch_kincaid_grade": None}
    wps = len(words) / sentence_count
    spw = sum(syllables(w) for w in words) / len(words)
    return {
        "flesch_reading_ease": 206.835 - 1.015 * wps - 84.6 * spw,
        "flesch_kincaid_grade": 0.39 * wps + 11.8 * spw - 15.59,
    }

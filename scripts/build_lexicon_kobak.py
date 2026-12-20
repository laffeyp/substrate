# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds the two Kobak excess-style lexicons from the published yearly counts and annotations.

Usage:
    uv run python scripts/build_lexicon_kobak.py <yearly-counts.csv.gz> <excess_words.csv> <out_dir>

Both inputs come from the `results/` folder of github.com/berenslab/llm-excess-vocab at the commit
in `COMMIT`. `<out_dir>` must exist; the script writes two files there:

- `kobak_style_2024.toml`: the 379 excess style words of 2024;
- `kobak_style_2024_rare.toml`: the 291 of them with a 2024 frequency below 0.02.

It writes neither and exits 1 when the selection does not give 379 and 291 words.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import math
import sys
from collections.abc import Iterator
from pathlib import Path

COMMIT = "53db991afc251782106cd817a1c3fa47a4d41781"
REPO = "https://github.com/berenslab/llm-excess-vocab"
YEAR = 2024
LEAST_FREQUENCY = 1e-4
LEAST_GAP = 0.01
RARE_BELOW = 0.02
WORDS_IN_THE_PAPER = 379
RARE_WORDS_IN_THE_PAPER = 291


def _rows_of_counts(path: Path) -> list[list[str]]:
    with gzip.open(path, "rt", encoding="utf-8") as file:
        return list(csv.reader(file))


def _annotated_kinds(path: Path) -> dict[str, str]:
    with path.open(encoding="utf-8") as file:
        return {row["word"]: row["type"] for row in csv.DictReader(file)}


def _yearly_frequencies(rows: list[list[str]]) -> Iterator[tuple[str, dict[int, float]]]:
    header, *counted, totals = rows
    years = [int(year) for year in header[1:]]
    for word, *counts in counted:
        yield (
            word,
            {
                year: (int(count) + 1) / (int(total) + 1)
                for year, count, total in zip(years, counts, totals[1:], strict=True)
            },
        )


def _is_plain_word(word: str) -> bool:
    return len(word) >= 4 and all("a" <= letter <= "z" for letter in word)


def _is_in_excess(frequencies: dict[int, float]) -> bool:
    frequency = frequencies[YEAR]
    if frequency < LEAST_FREQUENCY or frequencies[YEAR - 1] < LEAST_FREQUENCY:
        return False
    two_years_before, three_years_before = frequencies[YEAR - 2], frequencies[YEAR - 3]
    expected = two_years_before + max((two_years_before - three_years_before) * 2, 0.0)
    least_log_ratio = math.log10(2) - (math.log10(frequency) + 4) * (math.log10(2) / 4)
    return math.log10(frequency / expected) > least_log_ratio or frequency - expected > LEAST_GAP


def excess_style_words(rows: list[list[str]], kinds: dict[str, str]) -> list[tuple[str, float]]:
    return [
        (word, frequencies[YEAR])
        for word, frequencies in _yearly_frequencies(rows)
        if _is_plain_word(word) and kinds.get(word) == "style" and _is_in_excess(frequencies)
    ]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _lexicon(name: str, description: str, words: list[str], inputs_sha256: str) -> str:
    lines = [
        "[lexicon]",
        f'name = "{name}"',
        "version = 1",
        'preprocessing = "substrate-text-1"',
        'kind = "words"',
        f'description = "{description}"',
        'source = "Kobak, González-Márquez, Horvát & Lause (2025), Science Advances 11(27), eadt3813; '
        'arXiv 2406.07016"',
        f'data = "{REPO} at {COMMIT}"',
        'licence = "MIT (Copyright (c) 2024 Dmitry Kobak, Rita González-Márquez)"',
        'built_by = "scripts/build_lexicon_kobak.py"',
        "construction = \"Repeats the selection in the authors' scripts/03-figures.ipynb (cells 3, 7, 12, 25-26) on "
        "their yearly counts and their style annotations; the result equals the notebook's saved output.\"",
        f"inputs_sha256 = {inputs_sha256}",
        "",
        "[entries]",
        "words = [",
        *[f'  "{word}",' for word in words],
        "]",
        "",
    ]
    return "\n".join(lines)


def main(arguments: list[str]) -> int:
    counts, annotations, folder = (Path(argument) for argument in arguments[1:4])
    chosen = excess_style_words(_rows_of_counts(counts), _annotated_kinds(annotations))
    words = sorted(word for word, _ in chosen)
    rare = sorted(word for word, frequency in chosen if frequency < RARE_BELOW)
    if (len(words), len(rare)) != (WORDS_IN_THE_PAPER, RARE_WORDS_IN_THE_PAPER):
        print(
            f"selection gave {len(words)} and {len(rare)}, the paper reports "
            f"{WORDS_IN_THE_PAPER} and {RARE_WORDS_IN_THE_PAPER}",
            file=sys.stderr,
        )
        return 1
    inputs = f'{{ yearly_counts = "{_sha256(counts)}", excess_words = "{_sha256(annotations)}" }}'
    (folder / "kobak_style_2024.toml").write_text(
        _lexicon(
            "kobak-style-2024",
            "The 379 PubMed excess words of 2024 the authors annotated as style words.",
            words,
            inputs,
        ),
        encoding="utf-8",
    )
    (folder / "kobak_style_2024_rare.toml").write_text(
        _lexicon(
            "kobak-style-2024-rare",
            "The 291 excess style words of 2024 with a 2024 frequency below 0.02: the paper's rare set, figure S6.",
            rare,
            inputs,
        ),
        encoding="utf-8",
    )
    print(f"kobak: {len(words)} style words, {len(rare)} rare")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

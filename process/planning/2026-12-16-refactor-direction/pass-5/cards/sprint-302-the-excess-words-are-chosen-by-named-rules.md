---
id: 302
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 302 — the excess words are chosen by named rules

## scope

`scripts/build_lexicon_kobak.py` reads its two files at the edge, works out the frequencies and chooses the words in functions that take values, and writes the same two lexicons byte for byte.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/build_lexicon_kobak.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- For the same two inputs, both files are the same bytes, the line printed is the same, and a selection that does not give 379 and 291 words writes neither file and exits 1.
- The three arguments stay, in their order.

## artifact contract

### Files created

- none

### Files modified

- `scripts/build_lexicon_kobak.py`

### Edits

**`scripts/build_lexicon_kobak.py`**, the whole file. New:

```python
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
    return (
        math.log10(frequency / expected) > least_log_ratio or frequency - expected > LEAST_GAP
    )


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
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format scripts/build_lexicon_kobak.py`.

### Content assertions

- The choice, on a table small enough to work out by hand. `delves` rose and is chosen, `tables` did not, `model` is no style word, `ab` is too short:

```
uv run --locked --extra dev --python 3.12 python -c '
from scripts.build_lexicon_kobak import excess_style_words
rows = [["", "2021", "2022", "2023", "2024"],
        ["delves", "9", "9", "99", "999"],
        ["tables", "999", "999", "999", "999"],
        ["model", "9", "9", "99", "999"],
        ["ab", "9", "9", "99", "999"],
        ["total", "99999", "99999", "99999", "99999"]]
kinds = {"delves": "style", "tables": "style", "model": "content", "ab": "style"}
assert excess_style_words(rows, kinds) == [("delves", 0.01)]
rows.insert(2, rows[1].copy())
assert excess_style_words(rows, kinds) == [("delves", 0.01), ("delves", 0.01)]
'
```

- `sh -c '! uv run --locked --extra dev --python 3.12 python scripts/build_lexicon_kobak.py /nonexistent.gz /nonexistent.csv /tmp 2>/dev/null'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/build_lexicon_kobak.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/build_lexicon_kobak.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 14: the cut-off, the projection and the two thresholds are one question, `_is_in_excess`; the shape of a word is another.
- 16: the counts the paper reports and its thresholds are named once.
- 17: `p`, `p1`, `q2` and `q3` are the frequencies of 2024 and of one, two and three years before it.
- 18: the choice takes rows and kinds; `main` reads and writes.

## done criteria

Each threshold of the paper has a name, and the choice can be tried on a table typed by hand.

## notes

E5 correction, 2026-12-20: the first stop found that a dictionary would collapse duplicate count rows, which the old `select` retained in its list. The new selection remains a list of `(word, frequency)` pairs; both sorted outputs retain every selected row. The content assertion covers a repeated row as well as the original four cases.

The lexicons the script built are in substrate-ui, `topologies/session/language_analysis/text_measurement/lexicons/`, and name it in `built_by`, so its name and place stay. Its inputs are not in either repository, so no check here builds them again.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

---
id: 861
status: pending
phase: 5
pass_kind: functional
---

# Sprint 861 — each window study gives a text and a minimum

*Committed in substrate-ui.*

## scope

In `language_window_minimums.py` one criterion judges every measure, one function writes every section, and each study says what it measures. The flag `bounded` goes, and the script finds the root of the repository again. It prints the same text.

## prerequisites

- 559 (changes `measures.py`)
- 851 (moves the script)

## context_files

- `../standards/python-form.md`, rules 8 and 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `scripts/archive/language_window_minimums.py`
- `topologies/session/language_analysis/text_measurement/measures.py` and `relation.py`, the functions the script calls

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- The printed text stays, byte for byte: the seeds, the order in which random values are drawn, the grid and the limits are the same.

## artifact contract

### Files created

- none

### Files modified

- `scripts/archive/language_window_minimums.py`
- `scripts/checks/baselines/names.json`, one entry goes

### Edits

1. The text as it stands, for the assertion below. It takes some ten seconds:

```
PYTHONPATH=. uv run --project . python scripts/archive/language_window_minimums.py > "$TMPDIR/windows.before"
```

2. **`scripts/archive/language_window_minimums.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Find the shortest text on which each language measure can be trusted.

The criterion was fixed before anything was measured. A length is enough for a measure when, over
many windows of that length,
  (a) bias: the mean differs from the reference by at most 5% of the reference, or by 0.05 for the
      measures bounded near [-1, 1]: burstiness, LSM and DFA alpha; and
  (b) spread: the standard deviation across windows is at most 10% of the reference, or 0.05 for
      the bounded measures.
The minimum is the shortest length on the grid that meets both. If none does, the measure has no
minimum on this grid, and its values are compared only at equal lengths.

References: windows of 6,400 words of real text; for DFA the true alpha of white noise, 0.5; for
burstiness the B of gaps at random.

The text is 600 recorded replies (tests/fixtures/language/replies/length_drift_2026-10-12_k299). The
replies of each model are joined in order and cut into windows that do not overlap.

Usage: language_window_minimums.py   (prints markdown)
"""

from __future__ import annotations

import json
import math
import random
import statistics
import sys
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from topologies.session.language_analysis.text_measurement import parse, words  # noqa: E402
from topologies.session.language_analysis.text_measurement.measures import (  # noqa: E402
    compression_ratio,
    dfa,
    entropy,
    heaps,
    zipf,
)
from topologies.session.language_analysis.text_measurement.relation import lsm  # noqa: E402

REPLIES = ROOT / "tests/fixtures/language/replies/length_drift_2026-10-12_k299"
REPLY_FILES = ("glm-5.2_cloud.jsonl", "kimi-k2.7-code_cloud.jsonl")
GRID = (25, 50, 100, 200, 400, 800, 1600, 3200)
OCCURRENCES = (3, 5, 10, 20, 40, 80)
REFERENCE = 6400
MAX_WINDOWS = 200
BOUNDED_LIMIT = 0.05
NONE_FOUND = "none on the grid"

type Words = list[str]
type Measure = Callable[[Words], float | None]


class Study(NamedTuple):
    text: str
    minimum: int | None


class Criterion(NamedTuple):
    reference: float
    scale: float
    bias: float
    spread: float

    def is_met_by(self, values: list[float]) -> bool:
        bias = abs(statistics.fmean(values) - self.reference) / self.scale
        return bias <= self.bias and statistics.stdev(values) / self.scale <= self.spread


def relative_to(reference: float) -> Criterion:
    return Criterion(reference, abs(reference), 0.05, 0.10)


def bounded_around(reference: float) -> Criterion:
    return Criterion(reference, 1.0, BOUNDED_LIMIT, BOUNDED_LIMIT)


def section(title: str, introduction: str, columns: str, rows: list[str]) -> str:
    rule = "|" + "---|" * (columns.count("|") - 1)
    return "\n".join([f"### {title}\n", f"{introduction}\n", columns, rule, *rows])


def judged_study(
    title: str,
    introduction: str,
    columns: str,
    values_of: dict[int, list[float]],
    criterion: Criterion,
) -> Study:
    rows, minimum = [], None
    for length, values in values_of.items():
        if len(values) < 2:
            rows.append(f"| {length} | — | — | — | — |")
            continue
        is_enough = criterion.is_met_by(values)
        if is_enough and minimum is None:
            minimum = length
        mean, deviation = statistics.fmean(values), statistics.stdev(values)
        answer = "yes" if is_enough else "no"
        rows.append(f"| {length} | {len(values)} | {mean:.4f} | {deviation:.4f} | {answer} |")
    text = section(title, introduction, f"| {columns} | mean | SD | meets both |", rows)
    return Study(f"{text}\n\nMinimum: {minimum or NONE_FOUND}.\n", minimum)


def words_of_replies(path: Path) -> Words:
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) != 300:
        raise AssertionError(f"expected 300 replies in {path.name}, found {len(lines)}")
    return [word for line in lines for word in words(parse(json.loads(line)["text"]))]


def windows(streams: list[Words], length: int) -> list[Words]:
    cut = [
        stream[start : start + length]
        for stream in streams
        for start in range(0, len(stream) - length + 1, length)
    ]
    return cut[:: max(1, len(cut) // MAX_WINDOWS)][:MAX_WINDOWS]


def real_text_study(title: str, measure: Measure, streams: list[Words]) -> Study:

    def values(length: int) -> list[float]:
        measured = [measure(window) for window in windows(streams, length)]
        return [value for value in measured if value is not None]

    references = values(REFERENCE)
    reference = statistics.fmean(references)
    return judged_study(
        title,
        f"Reference: mean {reference:.4f} over {len(references)} windows of {REFERENCE} words.",
        "words | windows",
        {length: values(length) for length in GRID},
        relative_to(reference),
    )


def lsm_study(streams: list[Words]) -> Study:

    def values(length: int) -> list[float]:
        texts = [parse(" ".join(window)) for window in windows(streams, length)]
        pairs = zip(texts[::2], texts[1::2], strict=False)
        matched = [lsm(first, second, min_words=0)["lsm"] for first, second in pairs]
        return [value for value in matched if value is not None]

    references = values(REFERENCE)
    reference = statistics.fmean(references)
    return judged_study(
        "LSM between two texts of one writer",
        "Pairs of consecutive windows from one model's replies. "
        f"Reference: mean {reference:.4f} over {len(references)} pairs of {REFERENCE}-word windows.",
        "words per text | pairs",
        {length: values(length) for length in GRID},
        bounded_around(reference),
    )


def dfa_study() -> Study:
    source = random.Random(306)  # noqa: S311

    def values(length: int) -> list[float]:
        measured = [dfa([source.gauss(0, 1) for _ in range(length)]) for _ in range(200)]
        return [value for value in measured if value is not None]

    return judged_study(
        "DFA alpha",
        "White noise (true alpha 0.5), 200 series per length; "
        "length is the number of values (sentences).",
        "values | series",
        {length: values(length) for length in GRID},
        bounded_around(0.5),
    )


def random_gap(source: random.Random, probability: float) -> int:
    gap = 1
    while source.random() >= probability:
        gap += 1
    return gap


def burstiness(gaps: list[int]) -> float:
    mean = sum(gaps) / len(gaps)
    deviation = math.sqrt(sum((gap - mean) ** 2 for gap in gaps) / len(gaps))
    return (deviation - mean) / (deviation + mean)


def burstiness_study() -> Study:
    source = random.Random(3060)  # noqa: S311
    probability = 0.02
    mean_gap = 1 / probability
    gap_deviation = math.sqrt((1 - probability) / probability**2)
    reference = (gap_deviation - mean_gap) / (gap_deviation + mean_gap)
    rows, minimum = [], None
    for count in OCCURRENCES:
        values = [
            burstiness([random_gap(source, probability) for _ in range(count - 1)])
            for _ in range(2000)
        ]
        mean = statistics.fmean(values)
        is_enough = abs(mean - reference) <= BOUNDED_LIMIT
        if is_enough and minimum is None:
            minimum = count
        answer = "yes" if is_enough else "no"
        rows.append(f"| {count} | {mean:.4f} | {statistics.stdev(values):.4f} | {answer} |")
    text = section(
        "Burstiness of one word",
        f"Occurrences at random (Bernoulli, p = {probability}); "
        f"the population B of those gaps is {reference:.4f}. "
        "2,000 words per count. Only the bias test applies: a mean over many words, "
        "not one word's B, is what a profile reports, "
        "so one word's spread is shown but not judged.",
        "| occurrences | mean B | SD | bias within 0.05 |",
        rows,
    )
    return Study(f"{text}\n\nMinimum: {minimum or NONE_FOUND} occurrences.\n", minimum)


def main() -> None:
    streams = [words_of_replies(REPLIES / name) for name in REPLY_FILES]
    print(f"Streams: {', '.join(str(len(stream)) for stream in streams)} words.\n")
    measures: dict[str, Measure] = {
        "Compression ratio": lambda window: compression_ratio(" ".join(window)),
        "Unigram entropy": entropy,
        "Zipf alpha": lambda window: zipf(window)["alpha"],
        "Heaps beta": lambda window: heaps(window)["beta"],
    }
    studies = {name: real_text_study(name, measure, streams) for name, measure in measures.items()}
    studies["LSM"] = lsm_study(streams)
    studies["DFA alpha"] = dfa_study()
    studies["Burstiness"] = burstiness_study()
    for study in studies.values():
        print(study.text)
    print("## Minimums\n")
    for name, study in studies.items():
        print(f"- {name}: {study.minimum or NONE_FOUND}")


if __name__ == "__main__":
    main()
```

3. The baseline and the format:

```
perl -ni -e 'print unless m{"substrate-ui/scripts/archive/language_window_minimums\.py"}' scripts/checks/baselines/names.json
uv run --project . ruff format scripts/archive
```

### Content assertions

- The text is the same, with the root of the repository on no path, in the shell that ran step 1: `env -u PYTHONPATH uv run --project . python scripts/archive/language_window_minimums.py | diff "$TMPDIR/windows.before" -`

### Command exit codes

- `uv run --project . ruff check scripts/archive` returns 0
- `uv run --project . ruff format --check scripts/archive` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 scripts/archive/language_window_minimums.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/archive/language_window_minimums.py` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0

## observation contract

None; the assertion compares the whole output.

## rules

- 12: the table, its heading and the line of the minimum were written four times.
- 13: how a measure is judged is a value, the criterion, where it was a flag read in four places.
- 17: the thirteen abbreviated names go.

## done criteria

The study can be run again, and prints what it printed.

## notes

The sections are printed once all are measured, where each was printed as it was ready.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

---
id: 292
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 292 — `python -m examples.word_count` counts the files it is given

## scope

`examples/word_count/command_line.py` is created. It reads the files named on the command line, takes `--partitions`, and holds `main()`. `examples/word_count/__main__.py` calls it, so the example runs with `python -m examples.word_count`.

## prerequisites

- 006 (creates `run_flags` and `run_example`)
- 289 (creates `examples/word_count/topology.py`)
- 291 (creates `DOCUMENTS` in `ci_configuration.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/command_line.py`"
- `examples/command_line.py`, as card 006 creates it
- `examples/word_count/topology.py` and `examples/word_count/ci_configuration.py`, as cards 289 and 291 create them

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `WordCount`

### Consumes

- the files under `context_files`

### Invariants

- The example has no `--model`, because it calls none.

## artifact contract

### Files created

- `examples/word_count/command_line.py`
- `examples/word_count/__main__.py`

### Files modified

- none

### Edits

**`examples/word_count/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The files and flags of the word count, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path

from examples.command_line import run_example, run_flags

from .ci_configuration import DOCUMENTS
from .topology import Document, WordCount


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.word_count",
        description="Counts the words of many text files at once and records the totals.",
        parents=[run_flags()],
    )
    parser.add_argument(
        "files",
        nargs="*",
        type=Path,
        metavar="FILE",
        help="a text file to count; three short texts if none is named",
    )
    parser.add_argument(
        "--partitions",
        type=int,
        default=4,
        help="into how many parts the words are divided to be added up; %(default)s",
    )
    return parser


def _read_document(path: Path) -> Document:
    return Document(name=str(path), text=path.read_text(encoding="utf-8"))


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    try:
        documents = tuple(map(_read_document, arguments.files)) or DOCUMENTS
        count = WordCount(documents, arguments.partitions)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return run_example(count.run(arguments.root))
```

**`examples/word_count/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the word count: `python -m examples.word_count --help` lists its flags."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.word_count --help | grep -q -- --partitions'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.word_count README.md CHANGELOG.md docs/api.md --root "$(mktemp -d)/words"'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/word_count` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/word_count` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/word_count` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/word_count` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 293 observes the command: the files it counts and what it refuses.

## rules

- 12: `run_flags` and `run_example` are the shared ones.
- 18: the files are read here, and the Topology is handed their text.
- 19: a file that cannot be read, or is not UTF-8, is told to the user as a usage error. `UnicodeDecodeError` is a `ValueError`.

## done criteria

`python -m examples.word_count README.md CHANGELOG.md` counts the two files into one record.

## notes

Without a file the example counts the documents of its CI configuration, as an example that calls a model takes its stand-ins from there. So every example runs with no argument.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.

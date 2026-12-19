---
id: 258
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 258 — `python -m examples.research_sweep` answers from files

## scope

`examples/research_sweep/command_line.py` is created with the example's arguments, the paths of the documents and `--question`, `read_document`, which reads one file, and `main()`. `examples/research_sweep/__main__.py` calls it. Without a path the command sweeps the three documents of the CI configuration.

## prerequisites

- 006, 008, 010 (create the shared command line, prompts and Responders)
- 256 (creates the question, the documents and the stand-ins)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples", which places files at the edge
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What the examples call"
- `examples/research_sweep/topology.py` and `examples/research_sweep/ci_configuration.py`, as cards 255 and 256 create them
- `src/substrate/examples/research_sweep.py`, `gather`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `ResearchSweep`

### Consumes

- the files under `context_files`

### Invariants

- A file is read and never written.
- A path that does not exist raises `FileNotFoundError`, as today.

## artifact contract

### Files created

- `examples/research_sweep/command_line.py`
- `examples/research_sweep/__main__.py`

### Files modified

- none

### Edits

**`examples/research_sweep/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The arguments of the research sweep, the documents it reads, and its run."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path

from examples.command_line import model_flags, run_example
from examples.prompts import prompt_environment
from examples.responders import model_responder
from substrate.models.model_call import Responder

from .ci_configuration import (
    DOCUMENTS,
    QUESTION,
    STAND_IN_CRITIC,
    STAND_IN_READER,
    STAND_IN_SYNTHESIZER,
)
from .topology import Document, ResearchSweep

MAX_DOCUMENT_CHARS = 8_000


def read_document(path: Path) -> Document:
    content = path.read_text(encoding="utf-8", errors="replace")
    if len(content) > MAX_DOCUMENT_CHARS:
        note = f"[{path.name} truncated at {MAX_DOCUMENT_CHARS} chars]"
        content = f"{content[:MAX_DOCUMENT_CHARS]}\n\n{note}"
    return Document(source=path.name, content=content)


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.research_sweep",
        description="Reads every document, names what is missing, and answers a question.",
        parents=[model_flags()],
    )
    parser.add_argument(
        "documents", nargs="*", type=Path, help="the files to read; three short texts if left out"
    )
    parser.add_argument("--question", default=QUESTION, help="what to answer; %(default)s")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    reader: Responder = STAND_IN_READER
    critic: Responder = STAND_IN_CRITIC
    synthesizer: Responder = STAND_IN_SYNTHESIZER
    if arguments.model is not None:
        reader = critic = synthesizer = model_responder(arguments.model)
    sweep = ResearchSweep(
        arguments.question,
        [read_document(path.expanduser()) for path in arguments.documents] or DOCUMENTS,
        reader=reader,
        critic=critic,
        synthesizer=synthesizer,
        prompts=prompt_environment("examples.research_sweep"),
        deterministic=arguments.model is None,
    )
    return run_example(sweep.run(arguments.root))
```

**`examples/research_sweep/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the research sweep: `python -m examples.research_sweep --help` lists its arguments."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.research_sweep --help | grep -q -- --question'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.research_sweep --root "$(mktemp -d)/sweep" README.md LICENSE'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/research_sweep` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/research_sweep` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/research_sweep` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/research_sweep` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 259 observes the command and the files it reads.

## rules

- 12: the shared flags, run, prompts and Responder are called as they are.
- 14: `read_document` reads one file; the old `gather` read a list.
- 18: the files are read here, and the Topology is handed their text.

## done criteria

The command sweeps the files it is given.

## notes

One model takes the three parts, because `--model` names one. The class takes three Responders, so a caller in Python can still give each part its own.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.

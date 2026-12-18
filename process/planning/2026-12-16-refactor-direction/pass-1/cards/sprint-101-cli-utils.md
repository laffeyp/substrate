# Sprint 101 — `cli/_common.py` becomes `cli/utils.py`

---
id: 101
status: pending
phase: 1
pass_kind: architecture
---

## scope

The helpers that several command modules call move from `src/substrate/cli/_common.py` to `src/substrate/cli/utils.py`, which also takes `FAILURE_KINDS` from `_support/kinds.py`. `cli/_common.py` re-exports them, and keeps the four helpers that have one caller until cards 102, 106 and 121 take each to its caller. Verifiable property: `src/substrate/cli/utils.py` passes the structure test and the form lint, no function is defined in both files, and every name `_common` gave its importers still imports from it.

## prerequisites

- 012 (creates `src/substrate/event/kinds.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("The target tree", "Placement of the rest of `_support/`")
- `src/substrate/cli/_common.py`
- `src/substrate/_support/kinds.py`, for `FAILURE_KINDS`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No helper's body changes, except that `_failure_summary` reads `FAILURE_KINDS` by its own name and `_resolve_version` finds its imports at the top.
- `process/signals/` is not modified.

## artifact contract

### Files created

- `src/substrate/cli/utils.py` (by `git mv` from `src/substrate/cli/_common.py`)

### Files modified

- `src/substrate/cli/_common.py` (written again)

### Steps

**1.** `git mv src/substrate/cli/_common.py src/substrate/cli/utils.py`. Steps 2 to 6 edit `src/substrate/cli/utils.py`; line numbers are those of `_common.py` before the move.

**2.** Lines 3–4, old:

```python
"""Helpers shared by the command modules: exit codes, the stderr console, `path.py:attribute`
loading, event-line formatting, and the tailing drivers."""
```

new:

```python
"""Holds what the commands share: exit codes, stderr output, module loading and event lines."""
```

**3.** Lines 18–20, old:

```python
from substrate._support.kinds import FAILURE_KINDS
from substrate.record.live import attach
from substrate.record.record_reader import read_record
```

new:

```python
from substrate.event.kinds import (
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
)
from substrate.record.live import attach
```

**4.** Lines 54–67, old:

```python
_FAILURE_KINDS = FAILURE_KINDS


def _failure_summary(root: Path) -> tuple[dict[str, int], int]:
    counts: dict[str, int] = {}
    for env in read_record(root):
        kind = str(env.get("kind", ""))
        if kind in _FAILURE_KINDS:
            short = kind.removeprefix("substrate.")
            counts[short] = counts.get(short, 0) + 1
    return counts, sum(counts.values())


def _producer_label(ref: dict[str, Any] | None) -> str:
```

new:

```python
FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)


def _producer_label(ref: dict[str, Any] | None) -> str:
```

**5.** Lines 91–105, old:

```python
async def _run_maybe_tailing(
    rt: Any, topology: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(rt.run(topology), record_root, tail_live, verbose)


async def _resume_maybe_tailing(
    rt: Any, topology: Any, resume_event: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(
        rt.resume(topology, resume_event=resume_event), record_root, tail_live, verbose
    )


async def _drive_maybe_tailing(coro: Any, record_root: Path, tail_live: bool, verbose: bool) -> Any:
```

new:

```python
async def _drive_maybe_tailing(coro: Any, record_root: Path, tail_live: bool, verbose: bool) -> Any:
```

**6.** Lines 133–143, the end of the file, old:

```python
    return result


def _resolve_version() -> str:
    from importlib.metadata import PackageNotFoundError
    from importlib.metadata import version as _dist_version

    try:
        return _dist_version("substrate-kernel")
    except PackageNotFoundError:  # pragma: no cover — bare source tree, no installed metadata
        return "0.0.0"
```

new:

```python
    return result
```

**7.** Create `src/substrate/cli/_common.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.cli.utils` by its old name and keeps the helpers of single commands."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version
from pathlib import Path
from typing import Any

from substrate.record.record_reader import read_record

from .utils import (
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_LOCKED,
    EXIT_OK,
    EXIT_PAUSED,
    EXIT_SIGINT,
    FAILURE_KINDS,
    _drive_maybe_tailing,
    _err,
    _format_event_line,
    _load_attr,
    _producer_label,
)
from .utils import FAILURE_KINDS as _FAILURE_KINDS

__all__ = [
    "EXIT_CONFIG",
    "EXIT_FAILED",
    "EXIT_LOCKED",
    "EXIT_OK",
    "EXIT_PAUSED",
    "EXIT_SIGINT",
    "_FAILURE_KINDS",
    "_err",
    "_failure_summary",
    "_format_event_line",
    "_load_attr",
    "_producer_label",
    "_resolve_version",
    "_resume_maybe_tailing",
    "_run_maybe_tailing",
]


def _failure_summary(root: Path) -> tuple[dict[str, int], int]:
    counts: dict[str, int] = {}
    for env in read_record(root):
        kind = str(env.get("kind", ""))
        if kind in FAILURE_KINDS:
            short = kind.removeprefix("substrate.")
            counts[short] = counts.get(short, 0) + 1
    return counts, sum(counts.values())


async def _run_maybe_tailing(
    rt: Any, topology: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(rt.run(topology), record_root, tail_live, verbose)


async def _resume_maybe_tailing(
    rt: Any, topology: Any, resume_event: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(
        rt.resume(topology, resume_event=resume_event), record_root, tail_live, verbose
    )


def _resolve_version() -> str:
    try:
        return _dist_version("substrate-kernel")
    except PackageNotFoundError:  # pragma: no cover — bare source tree, no installed metadata
        return "0.0.0"
```

### Content assertions

- `grep -q '^FAILURE_KINDS: frozenset\[str\] = frozenset($' src/substrate/cli/utils.py`
- `sh -c '! grep -nE "_FAILURE_KINDS|_failure_summary|_run_maybe_tailing|_resume_maybe_tailing|_resolve_version|read_record" src/substrate/cli/utils.py'`
- `sh -c '! grep -nE "_support" src/substrate/cli/utils.py src/substrate/cli/_common.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/utils.py src/substrate/cli/_common.py`
- `RUN ruff format --check src/substrate/cli/utils.py src/substrate/cli/_common.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/utils.py src/substrate/cli/_common.py`
- `RUN mypy src/substrate/cli/utils.py src/substrate/cli/_common.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/utils.py"`
- `RUN pytest tests/command_line`

## done criteria

`substrate.cli.utils` holds the helpers several commands share, and nothing else; `substrate.cli._common` still gives every name it gave.

## notes

- The four helpers with one caller never enter `utils.py`. They wait in `_common.py` because a card changes two files: 102 takes `_resolve_version` to `cli/__init__.py`, 106 takes `_failure_summary` and `_run_maybe_tailing` to `cli/run.py`, 121 takes `_resume_maybe_tailing` to `cli/resume.py`. Each is defined once after every card.
- `_common.py` carries the old name `_FAILURE_KINDS` until card 105 moves `cli/narrate.py` to `FAILURE_KINDS`.
- `cli/_common.py` is not run through the structure test: its name breaks rules 2 and 7 until card 459 removes it.
- `_support/kinds.py` keeps its own `FAILURE_KINDS` until `_support/` is removed; nothing in the command line reads it after this card.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.

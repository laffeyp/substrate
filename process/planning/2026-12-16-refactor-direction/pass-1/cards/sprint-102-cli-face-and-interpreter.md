# Sprint 102 — The `cli` package states its names

---
id: 102
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/cli/__init__.py` and `src/substrate/cli/interpreter.py`. The package face imports its errors from `substrate.exceptions` and its version helper from `cli/utils.py`, and lists its public names in `__all__`; `interpreter.py` opens with one plain sentence. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- 004 (defines `CRCMismatchError` and `RecordGapError` in `src/substrate/exceptions.py`)
- 101

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("Package faces", "Errors")
- `src/substrate/cli/__init__.py`
- `src/substrate/cli/interpreter.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `main` is defined before the command modules are imported, because each of them runs `from . import main`.
- The `NOTE` comment in `cli/__init__.py` stays: pass 4 carries it out.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/cli/__init__.py`
- `src/substrate/cli/interpreter.py`

### Steps

**1.** `src/substrate/cli/__init__.py`, lines 11–12, old:

```python
from .._support.errors import CRCMismatchError, RecordGapError
from ._common import _resolve_version
```

new:

```python
from ..exceptions import CRCMismatchError, RecordGapError
from .interpreter import own_interpreter_env, release_python_home
from .utils import _resolve_version
```

**2.** `src/substrate/cli/__init__.py`, lines 44–47, the end of the file, old:

```python
    stats,
    tail,
    validate,
)
```

new:

```python
    stats,
    tail,
    validate,
)

__all__ = ["main", "own_interpreter_env", "release_python_home"]
```

**3.** `src/substrate/cli/interpreter.py`, lines 3–13, old:

```python
"""The app's own Python interpreter and the processes it starts ().

The packaged app starts its server with `PYTHONHOME` set, because the bundled `python3` is a link
into the bundle and cannot find its standard library without it (`electron/main.js`, F10). Every
process the server starts inherited the variable: a session's `bash`, a run's checks, a CLI driver's
own shell. There a user's `python3` (any other interpreter) read the bundle's 3.14 library and died
with "Failed to import encodings module". The server calls `release_python_home` first thing: the
running interpreter has already found its home, and the processes it starts get the user's
environment. A process that runs the app's own interpreter takes its home back with
`own_interpreter_env`. Outside the packaged app `PYTHONHOME` is unset and both do nothing.
"""
```

new:

```python
"""Moves PYTHONHOME aside for child processes and restores it for the app's own interpreter."""
```

### Content assertions

- `grep -qF '__all__ = ["main", "own_interpreter_env", "release_python_home"]' src/substrate/cli/__init__.py`
- `sh -c '! grep -nE "_support|_common" src/substrate/cli/__init__.py'`
- `grep -q '^# NOTE: what is the cli used for' src/substrate/cli/__init__.py`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/__init__.py src/substrate/cli/interpreter.py`
- `RUN ruff format --check src/substrate/cli/__init__.py src/substrate/cli/interpreter.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/__init__.py src/substrate/cli/interpreter.py`
- `RUN mypy src/substrate/cli/__init__.py src/substrate/cli/interpreter.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/__init__.py or cli/interpreter.py"`
- `RUN pytest tests/command_line tests/agents/patterns/test_coding_gate_python_home.py`

## done criteria

`substrate.cli` states its public names, and both modules meet the form.

## notes

- The import of the command modules stays at the foot of `cli/__init__.py` with its `# noqa: E402, F401`: each command module registers itself on `main`, so it can load only after `main` exists.
- `__all__` holds the names that code outside `cli/` imports from it and that are not tests: `main` (`__main__.py`, `pyproject.toml`), `own_interpreter_env` (`research/assay/coding.py`, substrate-ui) and `release_python_home` (substrate-ui).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.

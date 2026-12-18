# Sprint 435 — `cli/interpreter.py` opens with one plain sentence

```yaml
---
id: 435
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (docstring). Written against substrate `fbddbee4`. No earlier card changes `src/substrate/cli/interpreter.py` after `fbddbee4`.

## scope

Replace the 11-line module docstring of `src/substrate/cli/interpreter.py` (lines 3–13) with one plain sentence saying what the file does. The old text has an empty citation `()`, cites `F10`, and names `electron/main.js`, a path that exists in neither repository. The property to check: line 3 equals the sentence below, the file is 27 lines, and the Python-home tests pass.

## prerequisites

- none
- Deck order: after 434.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/interpreter.py` (37 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 (license header) and lines 14–37 (blank line, imports, `OWN_PYTHONHOME`, both functions, `__all__`) are not changed.
- The module stays at `substrate.cli.interpreter`; its importers (`research/assay/coding.py`, three test files, substrate-ui `daemon/app_state.py`) are not changed (deck Settled S4).
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/interpreter.py`

### Steps

1. In `src/substrate/cli/interpreter.py`, replace lines 3–13.

   Old:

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

   New:

```python
"""Moves PYTHONHOME aside for child processes and restores it for the app's own interpreter."""
```

   The file goes from 37 to 27 lines; line 4 is the blank line and line 5 `from __future__ import annotations`.

### Content assertions

- `sed -n 3p src/substrate/cli/interpreter.py` prints `"""Moves PYTHONHOME aside for child processes and restores it for the app's own interpreter."""`.
- `test "$(wc -l < src/substrate/cli/interpreter.py | tr -d ' ')" = 27` returns 0.
- `sed -n 5p src/substrate/cli/interpreter.py` prints `from __future__ import annotations`.
- `sh -c "! grep -qE 'electron/main.js|F10|\(\)\.' src/substrate/cli/interpreter.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.cli.interpreter import __all__ as a; assert a == ['OWN_PYTHONHOME', 'own_interpreter_env', 'release_python_home']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/interpreter.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/interpreter.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/cli/interpreter.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/test_python_home.py tests/agents/patterns/test_coding_gate_python_home.py -q`

## observation contract

- The pytest command passes with no failure; the two modules are the tests that import `substrate.cli.interpreter` (`git grep -n 'cli.interpreter' -- tests`, besides the helper `tests/support/python_home.py`).
- No record changes by design. The full suite and project-wide gates run at chunk close (direction 25).

## done criteria

The file opens, after the license header, with one plain sentence saying what it does, and every command above returns 0.

## notes

- Deck Settled S2 gives the sentence form; the new line is 95 columns (W505 limit 100). The reason the module exists (the bundled interpreter's PYTHONHOME breaking child processes) belongs in the commit message, per the working agreement and chunk-1 Settled 9.
- The module is not command-line code; where it lives is deck Settled S4.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

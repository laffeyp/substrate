# Sprint 429 — `substrate/cli/__init__.py` states its part in `__all__`

```yaml
---
id: 429
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (package statement). Written against substrate `fbddbee4` as card 347 leaves it. Card 347 changes line 11 of `src/substrate/cli/__init__.py` (the exceptions import, to `..record.exceptions`) and no other line; the lines this card quotes and the line count are the same before and after 347.

## scope

Add `__all__ = ["main"]` to `src/substrate/cli/__init__.py`, so the package states its one public name, the click group `main` that `pyproject.toml:64` (`substrate = "substrate.cli:main"`) and `src/substrate/__main__.py:6` import. The property to check: `substrate.cli.__all__ == ["main"]`, and the command-line tests pass.

## prerequisites

- 347 (changes line 11 of `src/substrate/cli/__init__.py`)
- Deck order: first card of `DECK-chunk-2-cli.md`.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/__init__.py` (47 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 (license header), line 3 (module docstring) and lines 5–6 (the NOTE comment, comment 16, carried out in pass 4) are not changed.
- The import block at lines 36–47 and its `# noqa: E402, F401` are not changed.
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/__init__.py`

### Steps

1. In `src/substrate/cli/__init__.py`, after line 7, insert two lines, so that lines 7–9 read as below.

   Old (lines 7–9):

```python
from __future__ import annotations

import click
```

   New (lines 7–11):

```python
from __future__ import annotations

__all__ = ["main"]

import click
```

   PEP 8 places module dunders after the docstring and `from __future__` imports and before other imports. The file becomes 49 lines.

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import substrate.cli as c; assert c.__all__ == ['main']"` returns 0.
- `sed -n 9p src/substrate/cli/__init__.py` prints `__all__ = ["main"]`.
- `sed -n 5p src/substrate/cli/__init__.py` prints `# NOTE: what is the cli used for? I think this may be stalled out. Thats why substrate needs be`.
- `test "$(wc -l < src/substrate/cli/__init__.py | tr -d ' ')" = 49` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/cli/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line -q`

## observation contract

- The pytest command reports `40 passed` or more with no failure, as at `fbddbee4` (43 passed together with `tests/agents/patterns/test_coding_gate_python_home.py`).
- No record changes by design. The full suite and project-wide gates run at chunk close (direction 25).

## done criteria

`substrate.cli` lists `main` in `__all__`, and every command above returns 0.

## notes

- Pass-1 gate: "every `__init__.py` has an `import` and an `__all__`". At `fbddbee4`, `grep -LE '^__all__' src/substrate/cli/__init__.py` prints the file; this card is its only instance in `cli/`.
- `RecordReadingGroup` (line 15) is used only by `main`'s decorator and is not stated; nothing outside the file imports it (`git grep -n RecordReadingGroup`).
- A probe on a scratch file (deck inventory) showed ruff raises no E402 for imports after a `__all__` assignment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present.
- [x] Sprint sweet spot honored: 1 file, one concept.

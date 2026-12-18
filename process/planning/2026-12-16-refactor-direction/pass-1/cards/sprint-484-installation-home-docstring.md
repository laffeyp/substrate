# Sprint 484 — `installation/home.py` opens with one plain sentence

```yaml
---
id: 484
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/installation/home.py`.

## scope

Give `src/substrate/installation/home.py`, which has no module docstring, one plain sentence and the blank line that follows it. The property to check: line 3 is the sentence below, line 5 is `import os as _os`, and the tests that call `substrate_home` pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/installation/home.py` (11 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, and lines 3–11 keep their text and order. The file has no NOTE comment.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/installation/home.py`

### Steps

1. In `src/substrate/installation/home.py`, insert these two lines after line 2 (`# Copyright (C) 2026 Peter Laffey`), before `import os as _os`:

```python
"""Finds the directory substrate keeps its state in: `$SUBSTRATE_HOME`, else `~/.substrate`."""

```

   The file is then 13 lines.

### Content assertions

- `sed -n 3p src/substrate/installation/home.py` prints `"""Finds the directory substrate keeps its state in: `$SUBSTRATE_HOME`, else `~/.substrate`."""`.
- `sed -n 5p src/substrate/installation/home.py` prints `import os as _os`.
- `test "$(wc -l < src/substrate/installation/home.py | tr -d ' ')" = 13` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/installation/home.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/installation/home.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/installation/home.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/agents/tools/test_bash_environment.py -q`

## observation contract

- The pytest command passes as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The file opens with one plain sentence saying what it does, and every command above returns 0.

## notes

- Inventory instance D7 (no module docstring).
- The sentence is 95 columns; `W505` allows 100. The blank line after it is the one `ruff format` requires after a module docstring.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

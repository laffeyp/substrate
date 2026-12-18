# Sprint 655 — `tests/support/typed_ensemble.py` opens with one plain sentence

```yaml
---
id: 655
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 522 leaves the file (it changes line 10, an import, and keeps the file's length).

## scope

Give `tests/support/typed_ensemble.py`, a test helper module with no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of the file returns the sentence below, and the tests that import it pass.

## prerequisites

- 522

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/support/typed_ensemble.py` (84 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No code changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/typed_ensemble.py`

### Steps

1. In `tests/support/typed_ensemble.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from __future__ import annotations`), insert these two lines (the sentence, then a blank line):

```python
"""A typed ensemble topology: members answer, and a judge picks one at a quorum."""

```

   The file is then 86 lines.

### Content assertions

- `sed -n 3p tests/support/typed_ensemble.py` prints `"""A typed ensemble topology: members answer, and a judge picks one at a quorum."""`.
- `test "$(wc -l < tests/support/typed_ensemble.py | tr -d ' ')" = 86` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/typed_ensemble.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/typed_ensemble.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py -q`

No `mypy` command: the file is under `tests/`.

## observation contract

- The pytest command passes as after card 522; `test_typed_topology.py` imports the module directly and through `tests/kernel/typed_topology_negatives.py`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, row G4-53 (no module docstring). The last file of group 4; an odd count leaves it alone on its card. The sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

# Sprint 647 — `tests/examples/code_evolution_task.py` and `tests/kernel/robustness_topologies.py` open with one plain sentence

```yaml
---
id: 647
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No written card before this one changes either file.

## scope

Give `tests/examples/code_evolution_task.py` and `tests/kernel/robustness_topologies.py`, two test helper modules with no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the tests that import them pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/code_evolution_task.py` (15 lines)
- `tests/kernel/robustness_topologies.py` (302 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No code changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/code_evolution_task.py`
- `tests/kernel/robustness_topologies.py`

### Steps

1. In `tests/examples/code_evolution_task.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (the import of `CodingTask`), insert these two lines (the sentence, then a blank line):

```python
"""The coding task the code_evolution tests evolve a genome for."""

```

   The file is then 17 lines.

2. In `tests/kernel/robustness_topologies.py`, after line 2 and before line 3 (`from enum import StrEnum`), insert these two lines:

```python
"""Small topologies the robustness tests run: bad values, blobs, cooldowns and failing parts."""

```

   The file is then 304 lines.

### Content assertions

- `sed -n 3p tests/examples/code_evolution_task.py` prints `"""The coding task the code_evolution tests evolve a genome for."""`.
- `sed -n 3p tests/kernel/robustness_topologies.py` prints `"""Small topologies the robustness tests run: bad values, blobs, cooldowns and failing parts."""`.
- `test "$(wc -l < tests/examples/code_evolution_task.py | tr -d ' ')" = 17 && test "$(wc -l < tests/kernel/robustness_topologies.py | tr -d ' ')" = 304` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/code_evolution_task.py tests/kernel/robustness_topologies.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/code_evolution_task.py tests/kernel/robustness_topologies.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/code_evolution/test_code_evolution_join.py tests/examples/test_code_evolution_declared.py tests/kernel/test_robustness_failures.py tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py -q -m "not realmodel"`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4`; the first two files import `code_evolution_task`, the other three `robustness_topologies`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-37 and G4-38 (no module docstring). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

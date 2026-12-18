# Sprint 271 — the code-evolution example opens with one plain sentence

```yaml
---
id: 271
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/examples/code_evolution.py`.

## scope

Replace the module docstring of `src/substrate/examples/code_evolution.py` (lines 3–46, which cite "stage 5 of the substrate refactor" and name `tests/test_code_evolution_declared_383.py`, a path that does not exist) with one plain sentence saying what the file does. The property to check: the module docstring is one line, equal to the sentence below, and the three code-evolution test modules pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/code_evolution.py` (323 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed. The file has no NOTE comment.
- No line after the docstring changes. No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/code_evolution.py`

### Steps

1. Replace lines 3–46 (44 lines) with one line.

   Old (first and last lines of the block; every line from 3 to 46 goes, the diagram at lines 13–17 and the paragraphs on diversity and the stage-5 conversion included):

```python
"""code_evolution — an evolutionary (FunSearch-style) loop for writing code on the substrate.
...
(code_evolution has no committed ci_mode record, so nothing regenerates).
"""
```

   New:

```python
"""Evolves a program over generations: a model mutates it, a gate and a cost score it."""
```

   The file becomes 280 lines; line 5 is `from __future__ import annotations`.

### Content assertions

- `sed -n 3p src/substrate/examples/code_evolution.py` prints `"""Evolves a program over generations: a model mutates it, a gate and a cost score it."""`.
- `sed -n 5p src/substrate/examples/code_evolution.py` prints `from __future__ import annotations`.
- `test "$(wc -l < src/substrate/examples/code_evolution.py | tr -d ' ')" = 280` returns 0.
- `sh -c "! grep -niE 'stage 5|_383' src/substrate/examples/code_evolution.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/code_evolution.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/code_evolution.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/code_evolution.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/code_evolution/test_code_evolution_join.py tests/examples/test_code_evolution.py tests/examples/test_code_evolution_declared.py -q`

## observation contract

- code_evolution has no committed record. No record changes by design. The full suite runs at chunk close (checklist G).

## done criteria

The file opens, after the license header, with one plain sentence saying what it does, and every command above returns 0.

## notes

- The guard the old text named is now `tests/examples/test_code_evolution_declared.py`, which the command above runs.
- 89 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

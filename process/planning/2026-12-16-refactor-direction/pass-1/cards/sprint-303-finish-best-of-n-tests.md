---
id: 303
status: pending
phase: 1
pass_kind: docs
---

# Sprint 303 — finish the best-of-N loop and fragment tests

## scope

Finish `tests/agents/patterns/test_best_of_n.py` and `tests/agents/patterns/test_best_of_n_fragment.py`: each opens with one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/patterns/test_best_of_n.py`
- `tests/agents/patterns/test_best_of_n_fragment.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/patterns/test_best_of_n.py`
- `tests/agents/patterns/test_best_of_n_fragment.py`

### Edits

**`tests/agents/patterns/test_best_of_n.py`**, lines 3–10. Old:

```
"""Observation contract for the extracted best-of-N + correction loop (sprint 136, Wave-0).

Proves the SHARED builder works standalone with deterministic stand-in factories — select-passing,
correction-then-pass, exhausted — and the validator-extra-schema path (swebench's AppliedPatch is
emitted by the validator alongside the Verdict; this proves an extra validator schema reaches the
record). Mirrors coding_flow's CI-outcome tests on the extracted module; the record is the
observable (#24/#38).
"""
```

New:

```
"""Tests the best-of-N loop: a passing pick, a correction round, exhaustion, an extra schema."""
```

**`tests/agents/patterns/test_best_of_n_fragment.py`**, lines 2–4. Old:

```
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests that best_of_n_fragment returns a Fragment of the four best-of-N producers."""

from __future__ import annotations
```

### Content assertions

- `grep -qxF '"""Tests the best-of-N loop: a passing pick, a correction round, exhaustion, an extra schema."""' tests/agents/patterns/test_best_of_n.py`
- `grep -qxF '"""Tests that best_of_n_fragment returns a Fragment of the four best-of-N producers."""' tests/agents/patterns/test_best_of_n_fragment.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

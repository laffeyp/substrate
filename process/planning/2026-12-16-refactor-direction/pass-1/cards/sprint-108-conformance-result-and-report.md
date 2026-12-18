# Sprint 108 — Finish `conformance/result.py` and `conformance/report.py`

---
id: 108
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/conformance/result.py` and `src/substrate/conformance/report.py`: each opens with one plain sentence. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/conformance/result.py`
- `src/substrate/conformance/report.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/conformance/result.py`
- `src/substrate/conformance/report.py`

### Steps

**1.** `src/substrate/conformance/result.py`, lines 2–4, old:

```python
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Defines the result of one conformance check, its status, and the report of a whole run."""

from __future__ import annotations
```

**2.** `src/substrate/conformance/report.py`, lines 3–21, old:

```python
"""The 17-check conformance suite — the v1.0 release gate (product §7; CT-5 spine).

Each check builds the smallest canonical topology that exercises one product-§7 property,
runs it, and asserts the property over the resulting RECORD (the product surface), returning
a typed CheckResult. Most properties are already proven per-wave in the test suite; this
module ASSEMBLES them behind one runnable gate (`substrate conformance`).

Three-state status — honesty over green-ness (the whole point of the A1 amendment):
  - PASS     the property holds.
  - FAIL     the property does not hold (the suite, and the CLI, exit non-zero).
  - DEFERRED the check is an explicit, spec-amended deferral (check 6, Level-3b byte-identity
             — product amendment A1.1). A DEFERRED check is NOT a pass and NOT a fail: it is
             surfaced distinctly, and the release-gate caller decides (v1.0 ships with
             check 6 deferred per A1.1). A deferred check must NEVER read as green — that is
             exactly the silent-pass the amendment exists to prevent.

The suite is pure-async and self-contained (it constructs its own topologies in a temp
dir); `substrate conformance` drives it via the CLI.
"""
```

new:

```python
"""Runs the 17 conformance checks in order and collects their results into one report."""
```

### Content assertions

- `grep -q '^"""Defines the result of one conformance check' src/substrate/conformance/result.py`
- `grep -q '^"""Runs the 17 conformance checks in order' src/substrate/conformance/report.py`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/conformance/result.py src/substrate/conformance/report.py`
- `RUN ruff format --check src/substrate/conformance/result.py src/substrate/conformance/report.py`
- `RUN ruff check --config ruff-form.toml src/substrate/conformance/result.py src/substrate/conformance/report.py`
- `RUN mypy src/substrate/conformance/result.py src/substrate/conformance/report.py`
- `RUN pytest tests/test_structure.py --runxfail -k "conformance/result.py or conformance/report.py"`
- `RUN pytest tests/conformance/test_conformance.py`

## done criteria

Both modules meet the form.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.

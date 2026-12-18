# Sprint 265 — finish the several-runs and sidecar tests

---
id: 265
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/record/test_runs_on_a_record.py` and `tests/record/test_sidecar.py` to the form: each opens with one plain sentence, and the first imports the kinds from `substrate.event.kinds` and `RunStatus` from `substrate.runtime.run_result`.

## prerequisites

- The core cards (001–060) that create `src/substrate/event/kinds.py` and that define `RunStatus` in `src/substrate/runtime/run_result.py`.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Imports of `_support` outside the library" and "Docstrings (rule 8)"
- `tests/record/test_runs_on_a_record.py`
- `tests/record/test_sidecar.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No test is added, removed, skipped or weakened.

## artifact contract

### Files created

none

### Files modified

- `tests/record/test_runs_on_a_record.py`
- `tests/record/test_sidecar.py`

### Edits

1. `tests/record/test_runs_on_a_record.py`, lines 2–4. Old:

```python
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""Tests reading a record of several runs: its spans, graph, narration, topology and replay."""

from __future__ import annotations
```

2. `tests/record/test_runs_on_a_record.py`, line 12. Old:

```python
from substrate._support.kinds import RUN_FINALISED, RUN_STARTED, RunStatus
```

New:

```python
from substrate.event.kinds import RUN_FINALISED, RUN_STARTED
from substrate.runtime.run_result import RunStatus
```

3. `tests/record/test_sidecar.py`, lines 3–9. Old:

```python
"""Off-bus sidecar tests (technical §3.8, §6.4; conformance check 14).

The load-bearing property is DIAGNOSTIC INVARIANCE (check 14): enabling the diagnostic
sidecar (or writer-stats) leaves the bus log bit-identical. Wall-clock `t` is the only
per-run-varying envelope field (excluded from D-8); the bit-identity comparison is over
every frame with `t` normalized out — kind, seq, schema, producer, payload, crc-modulo-t
must be identical whether diagnostics are on or off."""
```

New:

```python
"""Tests that diagnostic and writer-stats sidecars leave the run record unchanged."""
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Tests reading a record of several runs: its spans, graph, narration, topology and replay."""' tests/record/test_runs_on_a_record.py
grep -Fxq 'from substrate.event.kinds import RUN_FINALISED, RUN_STARTED' tests/record/test_runs_on_a_record.py
grep -Fxq 'from substrate.runtime.run_result import RunStatus' tests/record/test_runs_on_a_record.py
grep -Fxq '"""Tests that diagnostic and writer-stats sidecars leave the run record unchanged."""' tests/record/test_sidecar.py
sh -c '! grep -q "_support" tests/record/test_runs_on_a_record.py'
sh -c '! grep -q "§" tests/record/test_sidecar.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/test_runs_on_a_record.py tests/record/test_sidecar.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_runs_on_a_record.py tests/record/test_sidecar.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/record/test_runs_on_a_record.py tests/record/test_sidecar.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_runs_on_a_record.py tests/record/test_sidecar.py
```

## done criteria

Neither file names `_support`, each opens with its sentence, and both pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.

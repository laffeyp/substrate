# Sprint 259 — finish the graph and narration tests

---
id: 259
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/record/test_graph.py` and `tests/record/test_narrate.py` to the form: each opens with one plain sentence, and the first imports `SubstrateError` from `substrate.exceptions` and `RecordIncompleteError` from `substrate.record.exceptions`.

## prerequisites

- 004 (defines `SubstrateError` in `src/substrate/exceptions.py`)
- 005 (defines `RecordIncompleteError` in `src/substrate/record/exceptions.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Errors (rule 6)" and "Docstrings (rule 8)"
- `tests/record/test_graph.py`
- `tests/record/test_narrate.py`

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

- `tests/record/test_graph.py`
- `tests/record/test_narrate.py`

### Edits

1. `tests/record/test_graph.py`, lines 3–8. Old:

```python
"""Graph-projection tests (Wave 12 prep): topology_graph (static structure) and run_graph
(dynamic run-as-graph). Both are pure read-only projections — same record, same graph; they
accept a root path or an iterable of envelopes; they cite seqs. These pin the structure/edges,
the spawn forest with lifecycle spans, the concurrency the spans encode, and the edge cases
(a still-running instance, a record with no manifest).
"""
```

New:

```python
"""Tests the topology graph and run graph projections of a run record."""
```

2. `tests/record/test_graph.py`, line 13. Old:

```python
from substrate._support.errors import RecordIncompleteError, SubstrateError
```

New:

```python
from substrate.exceptions import SubstrateError
from substrate.record.exceptions import RecordIncompleteError
```

3. `tests/record/test_narrate.py`, lines 3–10. Old:

```python
"""Narration projection tests (Wave 14).

Narration is a pure, deterministic, read-only projection over a run record: same log ->
same prose, no mutation, no wall-clock leakage. These tests pin (a) the lifecycle-noise
suppression contract, (b) the per-kind beat renderings (including every authoring
failure), (c) the summary tally, and (d) that it accepts both a root path and an iterable
of envelopes — the inspect-surface contract.
"""
```

New:

```python
"""Tests the narration projection that renders a run record as lines of prose."""
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Tests the topology graph and run graph projections of a run record."""' tests/record/test_graph.py
grep -Fxq 'from substrate.exceptions import SubstrateError' tests/record/test_graph.py
grep -Fxq 'from substrate.record.exceptions import RecordIncompleteError' tests/record/test_graph.py
grep -Fxq '"""Tests the narration projection that renders a run record as lines of prose."""' tests/record/test_narrate.py
sh -c '! grep -q "Wave 1" tests/record/test_graph.py tests/record/test_narrate.py'
sh -c '! grep -q "_support" tests/record/test_graph.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/test_graph.py tests/record/test_narrate.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_graph.py tests/record/test_narrate.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/record/test_graph.py tests/record/test_narrate.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_graph.py tests/record/test_narrate.py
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

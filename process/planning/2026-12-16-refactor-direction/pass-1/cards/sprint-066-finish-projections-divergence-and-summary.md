# Sprint 066 — finish `record/projections/divergence.py` and `record/projections/summary.py`

---
id: 066
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/record/projections/divergence.py` and `src/substrate/record/projections/summary.py` import each name from its home and open with one sentence. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 008, 012

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/record/projections/divergence.py`
- `src/substrate/record/projections/summary.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes
- `encoding.py` and `event/kinds.py` import nothing from `record/`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/projections/divergence.py`
- `src/substrate/record/projections/summary.py`

### Edits

`src/substrate/record/projections/divergence.py`, lines 3–5, old:

```python
"""The D-8 comparators: `first_divergence` and `all_divergences`, and the normalization that decides
what two records of the same topology are compared on. Deterministic, read-only, and the results
cite sequence numbers."""
```

New:

```python
"""Compares two run records and reports the first frame, or every field, where they differ."""
```

`src/substrate/record/projections/divergence.py`, line 16 of the file before this card, old:

```python
from ..._support.encoding import content_hash
```

New:

```python
from ...encoding import content_hash
```

`src/substrate/record/projections/summary.py`, lines 3–4, old:

```python
"""Two small projections of a record that the agent library's tools and the orchestration's tools
both read: the name a run was started under, and the payload its application ended on."""
```

New:

```python
"""Reads the name a run was started under and the last payload its application emitted."""
```

`src/substrate/record/projections/summary.py`, line 11 of the file before this card, old:

```python
from ..._support.kinds import RUN_STARTED
```

New:

```python
from ...event.kinds import RUN_STARTED
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/record/projections/divergence.py src/substrate/record/projections/summary.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/divergence.py src/substrate/record/projections/summary.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/divergence.py src/substrate/record/projections/summary.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/projections/divergence.py src/substrate/record/projections/summary.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/projections/divergence.py src/substrate/record/projections/summary.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "projections/divergence.py or projections/summary.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_comparator.py tests/record/test_inspect.py tests/agents/tools/test_inspect_record.py tests/test_public_api.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

`tests/agents/tools/test_inspect_record.py` covers `tools/record_tools.py`, the one caller of `run_name`. No test calls `terminal_output`; `tests/test_public_api.py` imports it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

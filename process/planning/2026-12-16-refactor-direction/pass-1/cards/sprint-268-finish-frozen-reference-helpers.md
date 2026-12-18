# Sprint 268 — finish the frozen-reference helpers

---
id: 268
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the module docstrings of `tests/support/frozen_model_calls.py` and `tests/support/manifest_field.py` with one plain sentence each, without stage, card or sprint numbers. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)"
- `tests/support/frozen_model_calls.py`
- `tests/support/manifest_field.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No function changes; `frozen_model_calls.py` stays a frozen reference.

## artifact contract

### Files created

none

### Files modified

- `tests/support/frozen_model_calls.py`
- `tests/support/manifest_field.py`

### Edits

1. `tests/support/frozen_model_calls.py`, lines 3–5. Old:

```python
"""Frozen copy of the pre-stage-6 model-call seam (`call_responder` family), preserved as the
byte-identity reference after the live functions were removed in card 407c. Do not edit to track
live code; it is the 'before.' Mirrors the pre*.py snapshot convention."""
```

New:

```python
"""A frozen copy of the old `call_responder` functions, the reference byte-identity tests read."""
```

2. `tests/support/manifest_field.py`, lines 3–8. Old:

```python
"""Comparing a frozen pre-conversion record with a fresh run across vocabulary v0.7.

The pre-374/377/378 records under `tests/support/` are history and stay as written; they predate
the manifest's `initial_producers` field (sprint 461). `all_divergences` names the whole
`topology` descriptor at seq 0 when only that field differs, so a comparison against a frozen
record removes exactly that explained difference and keeps every other one."""
```

New:

```python
"""Drops the seq-0 topology difference that only the `initial_producers` field explains."""
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""A frozen copy of the old `call_responder` functions, the reference byte-identity tests read."""' tests/support/frozen_model_calls.py
grep -Fxq '"""Drops the seq-0 topology difference that only the `initial_producers` field explains."""' tests/support/manifest_field.py
sh -c '! grep -q "card 407c" tests/support/frozen_model_calls.py'
sh -c '! grep -q "sprint 461" tests/support/manifest_field.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/support/frozen_model_calls.py tests/support/manifest_field.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/support/frozen_model_calls.py tests/support/manifest_field.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/support/frozen_model_calls.py tests/support/manifest_field.py
uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_model_request.py tests/agents/models/test_respond_seam.py
uv run --locked --extra dev --python 3.12 python -c "from tests.support.manifest_field import without_initial_producers"
```

## done criteria

Each file opens with its sentence, the two byte-identity test files pass, and `manifest_field.py` imports.

## notes

No test imports `tests/support/manifest_field.py`, so its check is the import alone.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.

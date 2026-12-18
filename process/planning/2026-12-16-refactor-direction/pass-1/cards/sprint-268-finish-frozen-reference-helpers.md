# Sprint 268 — finish `frozen_model_calls.py`, delete `manifest_field.py`

---
id: 268
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish the two helpers in `tests/support/` that were written for frozen references. `frozen_model_calls.py` is still read by two tests and gets a docstring of one plain sentence, without stage or card numbers. `manifest_field.py` is imported by nothing and is deleted.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Tests (rule 10)" and "Docstrings (rule 8)"
- `tests/support/frozen_model_calls.py`
- `tests/support/manifest_field.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No function of `frozen_model_calls.py` changes; it stays a frozen reference.
- No test is removed, skipped or weakened.

## artifact contract

### Files created

none

### Files modified

- `tests/support/frozen_model_calls.py`
- `tests/support/manifest_field.py` (deleted)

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

2. Before the deletion, this returns 0, so nothing but the file itself names the function or the module:

```sh
sh -c 'test -z "$(git grep -lE "without_initial_producers|support[./]manifest_field|support import .*manifest_field" -- "*.py" "*.toml" "*.sh" "*.yml" ":!tests/support/manifest_field.py")"'
```

3. Delete the file:

```sh
git rm tests/support/manifest_field.py
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""A frozen copy of the old `call_responder` functions, the reference byte-identity tests read."""' tests/support/frozen_model_calls.py
sh -c '! grep -q "card 407c" tests/support/frozen_model_calls.py'
test ! -e tests/support/manifest_field.py
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/support/frozen_model_calls.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/support/frozen_model_calls.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/support/frozen_model_calls.py
uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_model_request.py tests/agents/models/test_respond_seam.py
```

## done criteria

`frozen_model_calls.py` opens with its sentence, the two byte-identity test files pass, and `manifest_field.py` is gone.

## notes

`src/substrate/record/record_writer.py` has a method `_load_manifest_fields`; it has nothing to do with the deleted module, and the search in step 2 does not match it. Code nobody uses is deleted (rule 11 of `../standards/python-form.md`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.

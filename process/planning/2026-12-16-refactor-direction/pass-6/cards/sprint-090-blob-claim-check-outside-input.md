---
id: 090
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 090 — blob claim check outside input

## scope

`tests/record/test_blob_claim_check.py` retargets imports, removes `external=(Go,)`, adds `input_producer(Go)`, and resumes with `resume_with`.

## prerequisites

- 081

## context_files

- `tests/record/test_blob_claim_check.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `test_view_sees_full_payload_live_and_after_resume` still expects `ResumedSaw` with `n == BLOB_LEN`.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_blob_claim_check.py`

### Edits

**Imports:** `from substrate.topology.runtime import Runtime`, `from substrate.topology.topology import Initial, Topology`, keep `Producer` from `producer.producer`; add `from substrate.producer.input_producer import input_producer`.

Remove `from substrate.topology.definition import ...` and `from substrate.runtime.execution import Runtime`.

**After `class Go`**, add `_GO = input_producer(Go)`.

**`topo`:** set `producers=(_emit, _live, _resumed, _GO)`, delete `external=(Go,)`.

**`test_view_sees_full_payload_live_and_after_resume`:** replace

```python
    resumed = await Runtime(root, persistent=True).resume(topo, resume_event=Go(ok=True))
```

with

```python
    resumed = await Runtime(root, persistent=True).resume_with(
        topo,
        Initial(_GO, Go(ok=True)),
    )
```

### Content assertions

- `sh -c '! git grep -nE "external=|resume_event=|substrate\\.runtime|topology\\.definition" tests/record/test_blob_claim_check.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_blob_claim_check.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_blob_claim_check.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_claim_check.py -q` returns 0

## observation contract

None.

## self-review checklist

- [x] One file.
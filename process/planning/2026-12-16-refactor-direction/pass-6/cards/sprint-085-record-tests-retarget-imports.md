---
id: 085
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 085 — record tests retarget imports

## scope

Eleven test modules stop importing `substrate.runtime.execution`, `substrate.topology.definition`, and `substrate.producer.definition`; they import `Runtime` from `substrate.topology.runtime`, `Initial` and `Topology` from `substrate.topology.topology`, and `Producer` from `substrate.producer.producer` where needed.

## prerequisites

- Pass 6 src cards that delete `runtime/`, `topology/definition.py`, and `producer/definition.py` (deck `DECK-src.md`).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- Each file listed under **Files modified** below

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test body changes in this card; imports and `Runtime(...).run` call sites stay logically the same.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/projections/test_summary.py`
- `tests/record/test_attach.py`
- `tests/record/test_inspect.py`
- `tests/record/test_read_first_envelope.py`
- `tests/record/test_read_last_envelope.py`
- `tests/record/test_record_comparator.py`
- `tests/record/test_record_read_model.py`
- `tests/record/test_replay.py`
- `tests/record/test_sidecar.py`
- `tests/record/test_topology_manifest.py`
- `tests/substrate_language_models/test_metering.py`

### Edits

In every file above, apply every substitution that matches:

| Old import line | New import line |
| --- | --- |
| `from substrate.runtime.execution import Runtime` | `from substrate.topology.runtime import Runtime` |
| `from substrate.topology.definition import Initial, Topology` | `from substrate.topology.topology import Initial, Topology` |
| `from substrate.producer.definition import Producer` | `from substrate.producer.producer import Producer` |

`tests/record/test_inspect.py` and `tests/record/test_record_read_model.py` already import `Producer` from `producer.producer`; change only `Runtime` and `Topology` lines if present.

### Content assertions

- `sh -c '! git grep -nE "substrate\\.(runtime\\.execution|topology\\.definition|producer\\.definition)" tests/record/projections/test_summary.py tests/record/test_attach.py tests/record/test_inspect.py tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py tests/record/test_record_comparator.py tests/record/test_record_read_model.py tests/record/test_replay.py tests/record/test_sidecar.py tests/record/test_topology_manifest.py tests/substrate_language_models/test_metering.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/projections/test_summary.py tests/record/test_attach.py tests/record/test_inspect.py tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py tests/record/test_record_comparator.py tests/record/test_record_read_model.py tests/record/test_replay.py tests/record/test_sidecar.py tests/record/test_topology_manifest.py tests/substrate_language_models/test_metering.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` (same paths) returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/projections/test_summary.py tests/record/test_attach.py tests/record/test_inspect.py tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py tests/record/test_record_comparator.py tests/record/test_record_read_model.py tests/record/test_replay.py tests/record/test_sidecar.py tests/record/test_topology_manifest.py tests/substrate_language_models/test_metering.py -q` returns 0

## observation contract

None.

## rules

- 12: homes are those in `FORM-substrate.md` after pass 6.

## done criteria

The eleven files name no deleted module path.

## self-review checklist

- [x] One repeated retarget concept; listed files (C3).
- [x] Artifact contract is gradable.
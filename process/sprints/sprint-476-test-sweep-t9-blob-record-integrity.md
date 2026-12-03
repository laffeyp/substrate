# Sprint 476 — test sweep T9: test_blob_claim_check_095.py + test_record_integrity_250.py → declarations (stage 11, wave B)

```yaml
---
id: 476
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468, 471]
plan: stage-11 test-sweep breakdown, tranche T9
---
```

## scope

Convert `tests/test_blob_claim_check_095.py` (7 builder calls, 1 `b.view(`) and `tests/test_record_integrity_250.py` (5 calls, no hard pieces) to `Topology` values. Mapping proven in 468 (`8dfab020`) + 471 (`0a12f3c4`, View). Neither file may name `TopologyBuilder`/`b.*`. Behaviour-preserving (tests pass unchanged), not byte-identity — UNLESS a test pins a committed fixture (these read records / blob stores, so WATCH for it).

Mapping (468's + `View`): `b.producer_kind(...)` → `Producer(body, (E,))` (kind from body name; pin `name=` by `StrEnum` only where asserted); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)`; `b.view` → `View(...)`; `b.termination` → `Topology(termination=…)`; a lifecycle-kind subscriber needs `Topology(external=(ThatKind,))`. Assemble `Topology(...)`; `Runtime(...).run(topology)` unchanged.

## prerequisites
- 468 (core), 471 (View).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Trigger`/`View`/`Ctx`); `tests/test_blob_claim_check_095.py`, `tests/test_record_integrity_250.py` IN FULL; `tests/test_runtime.py` as the model; and, if either compares to a fixture, `tests/test_resume.py` (the qualname-pin pattern, committed `f60392da`).

## signal contract
### Emits
No new tag; same signals asserted (blob offload/claim-check; record integrity).
### Invariants
- Neither file names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_blob_claim_check_095.py`, `tests/test_record_integrity_250.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' tests/test_blob_claim_check_095.py tests/test_record_integrity_250.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_blob_claim_check_095.py tests/test_record_integrity_250.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0 (confirms no record/fixture touched, unless a pin is used — then still byte-identical).
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (blob offload past the threshold + claim-check resolution; record-integrity/torn-tail checks); per-file `pytest` shows the same tests passing; assert-line diff vs HEAD is line shifts only.

## done criteria
Both files build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite + golden master + mypy + lint green.

## notes
Behaviour-preserving. These touch blobs and record bytes, so if a test compares to a committed fixture or asserts a recorded `fingerprint.qualname`, pin the producer body `__qualname__` to the recorded value (cards 465/472), keep the fixture byte-identical, and FLAG it. STOP and report if the declaration cannot express something a test needs. Touch only these two files.

## self-review checklist
- [ ] Both files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only); any fixture kept byte-identical (pin flagged).
- [ ] Suite + golden master + mypy + lint green.
```

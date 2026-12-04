# Sprint 489 — drop the _RecordingBuilder stub; inspect to_registration() instead (stage 11, wave B, removal R5c)

```yaml
---
id: 489
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [464]
plan: stage-11 wave B removal; design r4:189 (Remove Dead Code for _RecordingBuilder)
---
```

## scope

Two assay tests use a hand-written `_RecordingBuilder` — a stub `TopologyBuilder` that records every `producer_kind` name an arm's topology registers — to assert which producer kinds an arm builds: `tests/test_assay_swebench_matrix.py` (`:81`) and `tests/test_container_solve_and_grade_arm.py` (`:33`). An arm now builds a `Topology` declaration (`assay/suite.py:41`), so the registration is reachable directly. Replace the stub with `Topology.to_registration()` (Substitute Algorithm, design r4:189 Remove Dead Code).

- Delete the `_RecordingBuilder` class in each file.
- Where a test did `b = _RecordingBuilder(); arm_topology(b); assert <b's recorded kinds>`, build the arm's `Topology` and read `topology.to_registration().producer_kinds` (keys are the kinds) — or read the `Topology`'s `producers` directly for the kinds. Keep each assertion's substance (the same set/names of producer kinds).
- Neither file may name `TopologyBuilder` or `_RecordingBuilder` after.

Behaviour-preserving: these tests inspect an arm's registered producer kinds; they back NO committed record. The assertions on the kinds are unchanged; only the inspection path changes from the stub to `to_registration()`.

## prerequisites
- 464 (`Topology.to_registration()` exists and yields the `Registration`).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `tests/test_assay_swebench_matrix.py`, `tests/test_container_solve_and_grade_arm.py` IN FULL; `src/substrate/assay/suite.py` (`Arm`, how `arm.build(case)` yields a `Topology`); `src/substrate/declaration.py` (`Topology.to_registration`, `producers`).

## signal contract
### Emits
No new tag. No committed record changes.
### Invariants
- Neither file names `TopologyBuilder`/`_RecordingBuilder`; each reads producer kinds via `to_registration()`/the `Topology`.
- Every test passes with the same kind assertions.

## artifact contract
### Files modified
- `tests/test_assay_swebench_matrix.py`, `tests/test_container_solve_and_grade_arm.py`
### Content assertions
- `grep -n 'TopologyBuilder\|_RecordingBuilder' tests/test_assay_swebench_matrix.py tests/test_container_solve_and_grade_arm.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_assay_swebench_matrix.py tests/test_container_solve_and_grade_arm.py -q` 0 (or `-m realmodel`/`--collect-only` if a test is realmodel-gated and its model is absent — flag it).
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test asserts the same arm producer kinds, now read from `to_registration()`; a per-file run shows the same tests passing; the assert-line diff is only the stub→to_registration change (the asserted VALUES unchanged).

## done criteria
`_RecordingBuilder` is gone from both files; the kind assertions read `to_registration()`; neither names the builder; the suite green. Two more builder references cleared.

## notes
Behaviour-preserving. Keep each assertion's substance — the set/names of producer kinds an arm registers — just read them from `topology.to_registration().producer_kinds` (or the `Topology.producers`' derived kinds) instead of the stub's recording. If a test used the stub to check something `to_registration()` cannot express, STOP and report. Touch only these two files. Do NOT touch `params_by_arm` (its own later card) or the `TopologyBuilder` class.

## self-review checklist
- [ ] `_RecordingBuilder` deleted from both; kinds read via `to_registration()`; grep clean.
- [ ] Every test passes with the same kind assertions.
- [ ] Suite + mypy + lint green.
```

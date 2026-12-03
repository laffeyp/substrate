# Sprint 472 — test sweep T5: test_resume.py + test_replay.py → declarations (stage 11, wave B)

```yaml
---
id: 472
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468]
plan: stage-11 test-sweep breakdown, tranche T5
---
```

## scope

Convert the inline builder topologies in `tests/test_resume.py` and `tests/test_replay.py` to `Topology` values. Both use only producer/trigger/initial (no routes/views/embedded) — the plain case of the mapping card 468 proved (committed `8dfab020`). Neither file may name `TopologyBuilder` after. These back NO committed record — behaviour-preserving (tests pass with unchanged assertions), not byte-identity.

Apply 468's mapping: `b.producer_kind(kind, schemas=[E], factory=lambda: body)` → `Producer(body, (E,))` (kind derives from the body name; pin `name=` via a `StrEnum` only if a test asserts a kind/id the derived name would not match); `b.initial(kind, input=x)` → `Initial(producer_obj, input=x)`; `b.trigger(id, subscription=Subscription(kinds={"E"}), predicate=p, starts=kind, input_builder=f, policy=…, cooldown=…)` → `Trigger(on=E, when=p, start=producer_obj, input=f, policy=…, cooldown=…, name=id)` over the typed `Ctx`; `b.termination(policy)` → `Topology(termination=policy)`; assemble `Topology(...)`; `Runtime(...).run(topology)` unchanged. Resume tests that pass a `resume_event` keep doing so (the `run`/`resume` signature takes the topology as before).

## prerequisites
- 468 (plain mapping proven).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`Ctx`); `tests/test_resume.py`, `tests/test_replay.py` IN FULL; `tests/test_runtime.py` (converted in 468) as the model.

## signal contract
### Emits
No new tag; same signals asserted (resume/replay behaviour).
### Invariants
- Neither file names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_resume.py`, `tests/test_replay.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.initial(\|b\.view(\|b\.route(' tests/test_resume.py tests/test_replay.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_resume.py tests/test_replay.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (resume from a torn/parked record; replay determinism); per-file `pytest` shows the same tests passing; the assert-line diff vs HEAD is line shifts only.

## done criteria
`test_resume.py` and `test_replay.py` build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite, mypy, lint green.

## notes
Behaviour-preserving, not byte-identical — the plain producer/trigger/initial case, mapping exactly 468's. Resume passes the topology plus its `resume_event` as before. Touch only these two files. STOP and report only if the declaration cannot express something a resume/replay test needs.

## self-review checklist
- [ ] Both files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only).
- [ ] Suite + mypy + lint green.
```

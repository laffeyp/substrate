# Sprint 484 — test sweep T16: four misc kernel test files → declarations (stage 11, wave B)

```yaml
---
id: 484
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468]
plan: stage-11 test-sweep breakdown, tranche T16
---
```

## scope

Convert four small test files to `Topology` values, so none names `TopologyBuilder`/`b.*`: `tests/test_prompt_fragment_interrupt.py` (4 calls), `tests/test_tool_count_args_097.py` (2), `tests/test_render_seed_alone_exceeds.py` (2), `tests/test_producer_timeout_error.py` (2). All plain (no routes/views/embedded). Mapping proven in 468 (`8dfab020`). Behaviour-preserving (tests pass with unchanged assertions), not byte-identity.

Mapping (the breakdown's): `b.producer_kind(...)` → `Producer(body, (E,))` (kind from body name; pin `name=` via `StrEnum` only where asserted); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)` over the typed `Ctx`; `b.termination` → `Topology(termination=…)`; lifecycle-kind subscriber → `Topology(external=(ThatKind,))`. Assemble `Topology(...)`; the run/interrupt/timeout invocation is unchanged.

## prerequisites
- 468 (core mapping).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`Ctx`); the four test files IN FULL; `tests/test_runtime.py` as the model; `tests/test_resume.py` (the qualname-pin, `f60392da`) if a fixture comparison appears.

## signal contract
### Emits
No new tag; same signals asserted (prompt-fragment interrupt; tool arg count; render seed size; producer timeout error).
### Invariants
- None of the four files names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_prompt_fragment_interrupt.py`, `tests/test_tool_count_args_097.py`, `tests/test_render_seed_alone_exceeds.py`, `tests/test_producer_timeout_error.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' <the four files>` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest <the four files> -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions; per-file `pytest` shows the same tests passing; assert-line diff vs HEAD is line shifts only.

## done criteria
The four files build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite + mypy + lint green.

## notes
Behaviour-preserving. If a test compares to a committed fixture, pin the body `__qualname__` (card 472) and FLAG. STOP and report if the declaration cannot express something. Touch only these four files. Parallel workers edit other test files — grade each card on its own files.

## self-review checklist
- [ ] The four files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only).
- [ ] Suite + mypy + lint green.
```

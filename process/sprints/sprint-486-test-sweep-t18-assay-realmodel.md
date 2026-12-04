# Sprint 486 — test sweep T18: assay + realmodel test files → declarations (stage 11, wave B, last sweep tranche)

```yaml
---
id: 486
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468]
plan: stage-11 test-sweep breakdown, tranche T18
---
```

## scope

Convert the last four inline-builder test files to `Topology` values, so none names `TopologyBuilder`/`b.*`: `tests/test_assay_control_plane.py` (2 calls), `tests/test_assay_grader_error_and_qualifiers.py` (2), `tests/test_metering.py` (2, `realmodel`-marked), `tests/test_assay_realmodel.py` (2, `realmodel`-marked). All plain. Mapping proven in 468 (`8dfab020`). Behaviour-preserving (tests pass with unchanged assertions), not byte-identity. This is the LAST inline-builder test-sweep tranche; after it, no test defines a topology with the builder except the builder-oracle tests and the `pre*` oracles, which retire with the builder.

Mapping: `b.producer_kind(...)` → `Producer(body, (E,))` (kind from body name; pin `name=` via `StrEnum` only where asserted); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)` over the typed `Ctx`; `b.termination` → `Topology(termination=…)`; lifecycle-kind subscriber → `Topology(external=(ThatKind,))`. Assemble `Topology(...)`; the assay Suite/Arm invocation is unchanged.

## prerequisites
- 468 (core mapping).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`Ctx`); the four test files IN FULL; `tests/test_runtime.py` + `tests/test_run_suite_with_salvage.py` (assay Arm→Topology, committed `ba2507a8`) as models.

## signal contract
### Emits
No new tag; same signals/assay results asserted.
### Invariants
- None of the four files names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_assay_control_plane.py`, `tests/test_assay_grader_error_and_qualifiers.py`, `tests/test_metering.py`, `tests/test_assay_realmodel.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' <the four files>` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_assay_control_plane.py tests/test_assay_grader_error_and_qualifiers.py -q` 0, same tests passing.
- For the two `realmodel`-marked files: `.venv/bin/python -m pytest tests/test_metering.py tests/test_assay_realmodel.py -m realmodel -q` passes (Ollama is live on this box; if a model it needs is absent, confirm they COLLECT clean — `--collect-only` — and the assertions are unchanged, and FLAG that the realmodel run was not exercised).
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (assay control-plane; grader error + qualifiers; metering tokens/time; the realmodel assay run); per-file `pytest` (or `--collect-only` for a realmodel file whose model is absent) shows the same tests; assert-line diff vs HEAD is line shifts only.

## done criteria
The four files build `Topology` values, name no `TopologyBuilder`, pass (or collect, for an unavailable realmodel) unchanged; suite + mypy + lint green. The inline-builder test sweep is then COMPLETE.

## notes
Behaviour-preserving. The two `realmodel` files are deselected by `-m "not realmodel"`, so run them with `-m realmodel` (Ollama is live) — if the needed model is absent, verify they collect clean and flag the unrun realmodel path; do NOT weaken a realmodel assertion. If a test compares to a committed fixture, pin the body `__qualname__` (card 472) and FLAG. Touch only these four files. Parallel workers edit other test files — grade each card on its own files.

## self-review checklist
- [ ] The four files build `Topology`; grep clean.
- [ ] Every non-realmodel test passes; the two realmodel files pass under `-m realmodel` or collect clean (flagged); assertions unchanged.
- [ ] Suite + mypy + lint green.
```

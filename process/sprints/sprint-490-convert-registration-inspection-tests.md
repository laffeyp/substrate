# Sprint 490 — convert the registration-inspection tests to to_registration() (stage 11, wave B, removal R5)

```yaml
---
id: 490
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [464]
plan: stage-11 wave B removal
---
```

## scope

Two tests build a topology on a `TopologyBuilder` and inspect the resulting registration (producer kinds, trigger ids/derived names): `tests/test_trigger_names_264.py` (`b = api.TopologyBuilder()`, asserts derived trigger names) and `tests/test_fewer_producers_263.py` (heavy registration inspection). Convert each to define its topology as a `Topology` and read `topology.to_registration()`.

- Define the test topology as a `Topology(producers=…, triggers=…, …)` (the proven mapping: `b.producer_kind(...)` → `Producer(body, (E,))` with kind derived from the body name, `b.trigger(...)` → `Trigger(on=E, when=…, start=…, input=…, name=id)`, etc.).
- Replace `b = TopologyBuilder(); topo(b); reg = b.build()` (and any `b._reg`) with `reg = topology.to_registration()`; the assertions on `reg.producer_kinds` / trigger ids / derived names are unchanged (same values).
- Neither file may name `TopologyBuilder`/`b.producer_kind`/`b.build` after.

Behaviour-preserving: these inspect a registration, back NO record; the asserted values (the derived names, the kinds, the "fewer producers" counts) are unchanged — only the construction + inspection path changes to the declaration.

## prerequisites
- 464 (`Topology.to_registration()`), 468 (the builder→declaration mapping).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `tests/test_trigger_names_264.py`, `tests/test_fewer_producers_263.py` IN FULL; `src/substrate/declaration.py` (`Topology`/`Producer`/`Trigger`/`to_registration`, name derivation); `tests/test_runtime.py` (a converted model, committed `8dfab020`).

## signal contract
### Emits
No new tag; no committed record changes.
### Invariants
- Neither file names `TopologyBuilder`/`b.*`; each builds a `Topology` and reads `to_registration()`.
- Every test passes with the same assertions (derived names, kinds, counts).

## artifact contract
### Files modified
- `tests/test_trigger_names_264.py`, `tests/test_fewer_producers_263.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.build(' tests/test_trigger_names_264.py tests/test_fewer_producers_263.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_trigger_names_264.py tests/test_fewer_producers_263.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (the trigger derived-name rules; the fewer-producers registration shape), now read from `to_registration()`; a per-file run passes; the asserted VALUES are unchanged.

## done criteria
Both files build `Topology` values and inspect `to_registration()`, name no `TopologyBuilder`, pass unchanged; suite + mypy + lint green.

## notes
Behaviour-preserving. These are declaration-behaviour tests (what names/kinds a topology registers), not builder-API tests — so CONVERT, do not retire. If an assertion checked a builder-only input-validation path (both-start-and-factory, etc.) that the declaration cannot reach, STOP and report (that is a builder-API check that retires with the builder, a different card). Touch only these two files. Parallel workers edit other test files — grade each card on its own files.

## self-review checklist
- [ ] Both files build `Topology` + read `to_registration()`; grep clean.
- [ ] Every test passes with the same assertions (values unchanged).
- [ ] Suite + mypy + lint green.
```

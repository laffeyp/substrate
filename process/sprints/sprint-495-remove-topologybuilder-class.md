# Sprint 495 — remove the TopologyBuilder class, the adapter, and __call__; narrow the param types (stage 11, wave B, removal R6a)

```yaml
---
id: 495
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [464, 487-494]
plan: stage-11 wave B removal; SEQUENCE :237 ("TopologyBuilder … removed"); design r4:165 (Parallel Change contract phase)
---
```

## scope

Every live caller now passes a `Topology`: the bundled topologies are declarations, the test-side builder references are gone (cards 468-494), and `Runtime` drives via `Topology.to_registration()` behind the `Registrable`/`BuilderFunction` bridge card 464 added. Remove the builder. This is the atomic contract phase of Parallel Change — the class, the bridge, `__call__` and the param types must change together or the tree is red between steps, so this is ONE card (a logged hard-rule-6 exception: an atomic removal). `Registration` STAYS for now as `Runtime`'s internal product (`to_registration()` returns it); a later card (R6b) eliminates it so `Runtime` reads the `Topology` directly.

- **`kernel/topology.py`:** delete `class TopologyBuilder`. KEEP `Registration`, `ProducerKindReg`, `TriggerReg`, `RouteReg`, `InitialReg` (returned by `to_registration()`). The topology registry (`_REGISTRY`, `register_topology`, `get_topology`) is typed `Callable[[TopologyBuilder], None]` — retype it to `Topology` (it registers/returns topologies, which are now `Topology`). Reword the module docstring.
- **`declaration.py`:** delete `Topology.__call__` and the `BuilderFunction` adapter and `as_registrable` (wherever they live — `declaration.py`/`kernel/topology.py`). KEEP `to_registration()` and the `_lower`/`_lower_transform`/`_wire_kind` helpers (`to_registration` uses them). Also narrow the `Callable[[api.TopologyBuilder], None]` param at `declaration.py:152` to `Topology` (the 495-worker inventory found it beyond the originally-listed sites). Reword the module docstring (lines 4/13/14).
- **`docs/api.md`:** regenerate it — it names `TopologyBuilder` at several lines (the `grep -rn 'TopologyBuilder' src/substrate` criterion does not cover `docs/`, but the generated page must drop the removed export). Run the api-docs generator; `test_the_committed_api_page_is_current` must pass.
- **`kernel/runtime.py`:** `run`/`resume`/`_drive` take `Topology` (not `Registrable | Callable[[TopologyBuilder], None]`); `_drive` does `reg = topology.to_registration()`. Remove the `TYPE_CHECKING` `TopologyBuilder` import and the bridge use.
- **`kernel/composition.py`, `topologies/session_registry.py`, `topologies/runs/hold.py`:** narrow each `Callable[[TopologyBuilder], None]` param/field type to `Topology`; drop the `TopologyBuilder` imports. Confirm every value actually passed is a `Topology` (it is — tests + bundled are all declarations); STOP and report if any caller still passes a builder function.
- **`cli.py:629`:** the validate path builds `api.TopologyBuilder()`; change it to `topology.to_registration()` (the validate lint reads the `Registration`). Reword the `:89` comment.
- **`api.py`:** remove the `TopologyBuilder` import (`:83`) and its `__all__` entry (`:182`).
- **Prose:** reword the remaining docstring/comment mentions in `topologies/conversation.py`, `pair_coding/__init__.py`, `adversarial_pair/__init__.py`, `game_of_life/__init__.py`, `reference/r1_ensemble_declared.py`, `kernel/triggers.py` so no committed string names `TopologyBuilder`.

Byte-identical: `Runtime` already drives via `to_registration()` through the adapter; calling it directly (the adapter removed) yields the same `Registration`, so every record is unchanged. The golden master must stay byte-identical, no record regenerated.

## prerequisites
- 464 (`to_registration()`), 487-494 (every caller is a `Topology`; no test/src live builder use left but the class itself).

## context_files
Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` — stage 11 (`:233-241`).
- `src/substrate/kernel/topology.py` IN FULL (`TopologyBuilder`, `Registration` + reg types, `BuilderFunction`/`as_registrable` if here, the registry).
- `src/substrate/declaration.py` IN FULL (`Topology.__call__`, `to_registration`, the `_lower`/`_wire_kind` helpers, the adapter if here).
- `src/substrate/kernel/runtime.py` (`run`/`resume`/`_drive`, the bridge).
- `src/substrate/kernel/composition.py`, `src/substrate/topologies/session_registry.py`, `src/substrate/topologies/runs/hold.py` (the param types + what they receive).
- `src/substrate/cli.py` (`:89`, `:629` validate path).
- `src/substrate/api.py` (`:83`, `:182`).

## signal contract

### Emits
No new tag. Every committed record is byte-identical.

### Invariants
- `TopologyBuilder` is gone; no code in `src/` imports, calls, or names it (prose included); `api` does not export it.
- `Runtime.run`/`resume`/`_drive` take `Topology` and drive via `to_registration()`; the `BuilderFunction` adapter + `as_registrable` are gone; `__call__` is gone.
- `Registration` + its reg types remain (internal product); `to_registration()` + `_lower`/`_wire_kind` remain.
- Every record byte-identical.

## artifact contract

### Files modified
- `src/substrate/kernel/topology.py`, `src/substrate/declaration.py`, `src/substrate/kernel/runtime.py`, `src/substrate/kernel/composition.py`, `src/substrate/topologies/session_registry.py`, `src/substrate/topologies/runs/hold.py`, `src/substrate/cli.py`, `src/substrate/api.py`, and the 6 prose files
- `docs/api.md` if the generator output changes (regenerate it); `WORKING_AGREEMENT.md` if a home note changes

### Content assertions
- `grep -rn 'TopologyBuilder' src/substrate` returns nothing (code AND prose).
- `grep -rn 'BuilderFunction\|as_registrable\|def __call__' src/substrate/declaration.py src/substrate/kernel/topology.py` — no `BuilderFunction`/`as_registrable`; `Topology.__call__` gone.
- `Runtime.run`/`resume` annotate `Topology`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` 0 failed.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0 (it reads `api`; confirm it does not import `TopologyBuilder`).
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean; `docs/api.md` current.

## observation contract

- The golden master is byte-identical (no record regenerated) — the proof that removing the adapter and calling `to_registration()` directly changed no driving.
- `conformance --no-perf` passes; a `substrate run` of a bundled topology still finalises.

## done criteria

`TopologyBuilder` is gone from `src/` (code and prose); `Runtime` takes `Topology` and drives via `to_registration()`; the adapter, `as_registrable` and `__call__` are gone; `Registration` remains internal; the golden master, conformance and both repos' suites green; `docs/api.md` current. The stage-11 done-when is met except for `Registration` (R6b removes it) and `params_by_arm` (its own card).

## notes
Atomic removal — the class, the bridge, `__call__`, the param types, `cli`, and the `api` export change together. Byte-identity is the guard: `Runtime` already produces the `Registration` via `to_registration()` through the adapter, so removing the adapter and calling it directly is the same bytes. If ANY caller still passes a builder function (not a `Topology`), STOP and report — the narrowing is unsafe until it converts. Keep `Registration` and the `_lower`/`_wire_kind` helpers; do NOT attempt the `Registration` removal here (R6b). Regenerate `docs/api.md` if the `run`/`resume` signatures or the exported names changed.

## self-review checklist
- [ ] `grep -rn 'TopologyBuilder' src/substrate` empty; `__call__`/`BuilderFunction`/`as_registrable` gone; `api` does not export it.
- [ ] `Runtime.run`/`resume`/`_drive` take `Topology`, drive via `to_registration()`; param types narrowed; `cli` validate uses `to_registration()`.
- [ ] `Registration` + `_lower`/`_wire_kind` kept; golden master byte-identical (no regen); conformance + both suites + mypy + lint green; `docs/api.md` current.
```

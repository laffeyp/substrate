# Sprint 388 — fix the declaration Producer state= form

```yaml
---
id: 388
status: closed
status_note: 2026-11-26. A latent defect in card 365's declaration.Producer state= form, surfaced by builder-387 when it refused to ship a green-but-wrong tool_loop conversion. Topology.__call__ built a factory that called the state factory on every invocation; the kernel calls the registered factory once per instance (per firing), so each firing got a FRESH body — the per-run state (prev_write anti-spin guard in tool_loop) was never shared, it reset every firing. The CI record would have passed equivalence (the calculator never calls write_file, so prev_write stays None and the bytes are identical) while the guard was dead in every real run. Fix (declaration.py Topology.__call__): build the body ONCE per __call__ (which runs once per run) — body = p.state() — and have the per-instance factory return that same body, so state is shared across firings within a run and fresh per run; set _factory.__qualname__ to the body's qualname for a legible record (matching the builder's start= sugar). The docstring that conflated the intent with the broken behaviour is corrected. Proven: tests/test_declaration_state_shared_388.py — the body is the same object across firings within a run and a different object across runs (the first test FAILED before the fix, PASSES after). No shipped topology uses state= (grep), so no record changes; 365, 373 and the golden master are byte-unchanged. Graded via the venv: 33 passed, mypy --strict clean. Unblocks card 387 (tool_loop).
phase: substrate-refactor-topology-conversion (sequence stage 5)
pass_kind: functional
depends_on: [365]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Fix the `declaration.Producer` `state=` form so a stateful body's state is created once per run and shared across the Producer's firings (fresh per run), as the docstring and the design intend. The defect: `Topology.__call__` handed the kernel a factory that re-ran the state factory per instance, minting fresh state per firing. tool_loop is the first `state=` user; the defect was latent since card 365. This is a declaration-layer correction, taken under resolve-and-record: the implementation did not match the documented contract, and no shipped topology uses `state=`, so no record changes. Builder-387 correctly halted on the green-but-wrong trap rather than shipping a dead guard.

## done criteria

A `state=` Producer's body is shared across firings within a run and fresh per run (`tests/test_declaration_state_shared_388.py`); 365, 373 and the golden master are byte-unchanged; mypy --strict clean. Closed.

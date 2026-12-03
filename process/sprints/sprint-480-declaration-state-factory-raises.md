# Sprint 480 — a raising state factory is refused as RegistrationError; convert F028 (stage 11, wave B)

```yaml
---
id: 480
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [464, 478]
plan: stage-11 test-sweep; the F028 gap recorded on BLACKBOARD 2026-12-03
---
```

## scope

Close a real behaviour gap between the builder and the declaration, then convert the one test that guards it.

`TopologyBuilder.producer_kind` wraps its `factory()` call so a factory that raises when built becomes a `RegistrationError` naming the kind (`kernel/topology.py:226-236`, "lens audit F028"). The declaration's `_producer_kind_reg` (`declaration.py:596`) does NOT: for a stateful Producer it runs `body = p.state()` at `:606`, OUTSIDE the try at `:645-652` — and that later try only calls `factory()`, which returns the already-built body and never raises. So a `state` factory that raises escapes as a bare error, not `RegistrationError`. Since stage 11 removes the builder, the declaration must match this refusal.

- **Src fix (`declaration.py`):** wrap the `body = p.state()` call so a raise becomes a `RegistrationError` naming the kind, with the SAME message shape the builder uses (`producer_kind "{kind}": its factory raised when built ({describe_error(exc)}); a factory returns the Producer's start callable and must build without side effects`). Compute `kind` before the `state` block (or reference `p.kind`) so the message can name it. The existing `factory()` try may stay (harmless) or be removed as dead, worker's choice — but a raising `state` factory must now raise `RegistrationError`.
- **Test conversion (`test_runtime_liveness_251.py`):** convert the last builder-using test, `test_a_factory_that_raises_is_refused_at_registration` (F028, `:117-122`), to build a `Topology` with `Producer(body, (Tick,), state=broken)` (a `state` factory that raises) and assert the `RegistrationError` through `topology.to_registration()`, keeping the assertion's substance. After it, `test_runtime_liveness_251.py` names no `TopologyBuilder` (grep clean) and card 478 is fully closed.

Byte-safe: no bundled or committed-record topology has a `state` factory that raises, so wrapping the call changes nothing for them — the golden master is byte-identical. The one observable change is that a raising `state` factory now yields `RegistrationError` instead of a bare error, which only F028 exercises.

## prerequisites

- 464 (`to_registration` / `_producer_kind_reg` is the registration path), 478 (the rest of `test_runtime_liveness_251.py` already converted; this finishes F028).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `src/substrate/declaration.py` — `_producer_kind_reg` (`:596-655`), the `p.state()` call (`:606`), the factory-error try (`:645-652`).
- `src/substrate/kernel/topology.py` — `producer_kind`'s factory-raises try (`:226-236`), to copy the `RegistrationError` message and behaviour exactly.
- `tests/test_runtime_liveness_251.py` IN FULL — especially F028 (`:117-122`) and how the other tests in it now build `Topology` values (converted in 478, in the working tree, not yet committed).

## signal contract

### Emits
No new tag. Every committed record is byte-identical.

### Invariants
- A Producer `state` factory that raises when built is refused as `RegistrationError` naming the kind, matching the builder.
- A non-raising `state` factory is unaffected; the golden master is byte-identical.
- `test_runtime_liveness_251.py` names no `TopologyBuilder`; F028 asserts `RegistrationError` through the declaration.

## artifact contract

### Files modified
- `src/substrate/declaration.py`, `tests/test_runtime_liveness_251.py`

### Content assertions
- `declaration.py`'s `_producer_kind_reg` wraps `p.state()` so a raise becomes `RegistrationError` naming the kind.
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' tests/test_runtime_liveness_251.py` returns nothing.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_runtime_liveness_251.py -q` 0, F028 and the rest passing.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` 0 failed.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test (F028, converted) builds a `Topology` whose Producer has a `state` factory that raises and asserts `topology.to_registration()` raises `RegistrationError` naming the kind — the same guarantee the builder gave. The error's message matches the builder's shape.
- The golden master is byte-identical; conformance passes.

## done criteria

A raising Producer `state` factory is refused as `RegistrationError` (matching the builder); F028 asserts it through the declaration; `test_runtime_liveness_251.py` names no `TopologyBuilder` and card 478 is fully closed; the golden master, conformance and both suites green.

## notes

The src change is small and byte-safe — it wraps an existing call so a raise is typed, nothing else. Match the builder's `RegistrationError` message exactly (copy it from `kernel/topology.py`) so F028's assertion (read its `match=` if any) holds. Do NOT change what a non-raising `state` factory does. This is the last builder reference in `test_runtime_liveness_251.py`; after it, that file is a clean declaration.

## self-review checklist

- [ ] `_producer_kind_reg` wraps `p.state()` → `RegistrationError` naming the kind, message matching the builder.
- [ ] F028 converted to assert `RegistrationError` via `to_registration()`; `test_runtime_liveness_251.py` grep clean.
- [ ] Golden master byte-identical (no regen); conformance + both suites + mypy + lint green.
```

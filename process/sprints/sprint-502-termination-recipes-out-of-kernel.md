# Sprint 502 — split policies.py: termination recipes move out to substrate.termination (stage 12, move-out 2)

```yaml
---
id: 502
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization)
pass_kind: architecture
depends_on: [500, 501]
plan: SEQUENCE :247 ("termination recipes … move out"); design r4:520 ("the recipes in policies.py … move out to … substrate.termination")
---
```

## scope

Design r4:520: "the recipes in `policies.py`" move out to `substrate.termination`. `kernel/policies.py` holds two things — the kernel §8 PRIMITIVES the runtime/supervisor interpret, and the standard RECIPES built on top. Split them: primitives stay in the kernel; recipes move to a new `src/substrate/termination.py` in the standard-modules layer (card 501's layer).

**Stay in `kernel/policies.py`** (the runtime interprets these): `Decision` (StrEnum), `TermContext` (dataclass), `TerminationPolicy` (the class — `decide`/`leaves`/`finalisation_payload`).

**Move to new `src/substrate/termination.py`** (the 8 recipe functions, lines 91-214): `threshold_count`, `finalise_on`, `all_completed`, `cancel_all_others`, `quiescence`, `pause_await_input`, `any_of`, `all_of`. `termination.py` imports the primitives it builds on: `from .kernel.policies import Decision, TermContext, TerminationPolicy`.

**Repoint importers.** 14 files import `kernel.policies` directly (`grep -rlnE 'kernel\.policies|from \.policies import|from \.\.kernel\.policies'`). For each, split by what it imports: a RECIPE name (the 8 above) comes from `substrate.termination`; a PRIMITIVE (`TerminationPolicy`/`Decision`/`TermContext`) stays `from …kernel.policies import …`. A file importing both gets two import lines. The ~123 files that use the recipes via `api.any_of`/`api.quiescence`/… are UNAFFECTED — `api.py` re-exports the public names unchanged.

**`api.py`:** its single `from .kernel.policies import (…)` block (lines 60-70) splits — the recipes now come `from .termination import (…)`, the primitives stay `from .kernel.policies import (…)`. The `__all__` names are unchanged (public surface identical).

**Extend the layers line** (`pyproject.toml`): `"substrate.composition | substrate.views"` → `"substrate.composition | substrate.termination | substrate.views"`. `termination` imports only `kernel.policies` (below it) and is independent of `composition`/`views`, so it joins the `|` layer.

Byte-identical: the recipes build `TerminationPolicy` objects whose `name` strings are unchanged (`"quiescence"`, `"any_of(...)"`, …) — the manifest records the termination by that name, so every record is unchanged. The golden master MUST stay byte-identical, no record regenerated.

## prerequisites
- 500 (`.kernel.policies` resolves), 501 (the standard-modules layer exists).

## context_files
Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` lines 518-546.
- `src/substrate/kernel/policies.py` IN FULL (the primitive/recipe split boundary).
- `src/substrate/api.py` lines 55-75 (the policies import block + `__all__` entries for these names).
- The 14 direct `kernel.policies` importers (`grep -rlnE 'kernel\.policies|from \.policies import' src/substrate scripts tests`).
- `pyproject.toml` `[tool.importlinter]` `layers`.

## signal contract
### Emits
No new tag. Every committed record byte-identical.
### Invariants
- `kernel/policies.py` holds only `Decision`/`TermContext`/`TerminationPolicy`; `src/substrate/termination.py` holds the 8 recipes and imports the primitives from `.kernel.policies`.
- Direct importers take recipes from `substrate.termination`, primitives from `kernel.policies`; `api.py`'s public names unchanged.
- `substrate.termination` is in the standard-modules layer; `lint-imports` passes (2 kept, 0 broken).
- Every record byte-identical.

## artifact contract
### Files modified
- `src/substrate/kernel/policies.py` (recipes removed), new `src/substrate/termination.py`, `api.py`, the other direct importers, `pyproject.toml` `layers`.
### Content assertions
- `test -f src/substrate/termination.py`; `grep -cE '^def (threshold_count|finalise_on|all_completed|cancel_all_others|quiescence|pause_await_input|any_of|all_of)\b' src/substrate/termination.py` is 8.
- `grep -nE '^def (threshold_count|any_of|all_of|quiescence)\b' src/substrate/kernel/policies.py` finds nothing (recipes gone from the kernel).
- `grep -nE 'class (Decision|TermContext|TerminationPolicy)\b' src/substrate/kernel/policies.py` finds all three (primitives stayed).
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` 0 failed.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept, 0 broken; `ruff check`/`ruff format --check` clean.

## observation contract
- The golden master is byte-identical (no record regenerated) — the proof the recipes relocated with no change to the `TerminationPolicy.name` strings the manifest records. `conformance --no-perf` passes; a bundled topology whose termination is `any_of(...)`/`quiescence` still finalises with the same recorded policy name.

## done criteria
The recipes live in `src/substrate/termination.py`; the primitives stay in `kernel/policies.py`; the 14 direct importers are split correctly; `api.py`'s public surface is unchanged; `substrate.termination` is in the standard-modules layer; the golden master, conformance and both suites + mypy + lint-imports + ruff green.

## notes
A SPLIT, not a whole-file move (contrast card 501). The `TerminationPolicy` class is a kernel primitive the runtime calls — it STAYS; only the convenience constructors move. Byte-identity guard: the recipe code is unchanged, so the `name` strings are unchanged. If a record moves, STOP — a recipe's `name` or a lambda diverged. Do NOT move the Predicate combinators or `log/attach` here (later cards). `api.py` stays (its removal is Architect-gated).

## self-review checklist
- [ ] `termination.py` has the 8 recipes (importing the 3 primitives from `.kernel.policies`); `policies.py` keeps only the 3 primitives.
- [ ] 14 direct importers split (recipes ← termination, primitives ← policies); `api.py` public names unchanged; layer line extended.
- [ ] Golden master byte-identical (no regen); conformance + both suites + mypy + lint-imports (2 kept, 0 broken) + ruff green.
```

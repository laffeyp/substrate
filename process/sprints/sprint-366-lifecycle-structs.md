# Sprint 366 — one Struct per lifecycle event

```yaml
---
id: 366
status: closed
status_note: 2026-11-24. src/substrate/lifecycle.py added beside constants.py: twelve frozen msgspec Structs (frozen, omit_defaults), one per constants.LIFECYCLE_KINDS, each with a wire_kind ClassVar, plus LIFECYCLE_STRUCT_BY_KIND. Emit sites and dict readers untouched (stages 4 and 10); ProducerRef reused from types.py. Graded by re-run: test_lifecycle_structs_366.py 27 passed (2/2 deterministic); mypy --strict clean; 25 emit-site variants across the twelve kinds each byte-identical to today's dict through encoding.py, including the empty RunFinalised() → {} (confirmed independently) and the UNSET case (absent resolved_input omitted vs an explicit None staying null). Canonical-home row added by the builder. Committed with the stage-3 batch.
phase: substrate-refactor-typed-pieces (sequence stage 3)
pass_kind: functional
depends_on: []
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

The twelve lifecycle kinds (`constants.py:71`, `LIFECYCLE_KINDS`, from the kernel v15 lifecycle table) are string constants whose payloads are dict literals built at each emit site, and readers re-parse them with `isinstance(payload, dict)` checks (`projections/`, `StartedCompletedCounts.update`, `producer_kind_from_lifecycle_payload`). Add one frozen `Struct` per lifecycle kind beside the old code, each encoding to the exact JSON the dict produces today. `TriggerFired` is the model in the design paper: `msgspec.UNSET` keeps an absent optional key absent (a `None` would encode `null`), and `omit_defaults` holds. This card adds the Structs and proves byte-identity; the emit sites and readers move to them at stage 4 and stage 10, not here.

## prerequisites

- none (added beside the old code; independent of card 365)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Lifecycle events" (the `TriggerFired` Struct, the `UNSET`/`omit_defaults` rule)
- `src/substrate/constants.py` — `LIFECYCLE_KINDS` and the reserved-namespace rule (lines 55–115)
- every emit site that builds a lifecycle dict today, and the readers that re-parse them (grep the twelve kinds; `projections/`, the `_emit`/failure paths in the runtime, `producer_kind_from_lifecycle_payload`)
- `src/substrate/encoding.py` — the canonical JSON encoder the byte-identity test compares through
- `src/substrate/types.py` — the id types (`InstanceId`, `ProducerKind`, `ContentHash`, `CanonicalValue`, `BlobRef`) the Structs field on
- `process/WORKING_AGREEMENT.md` — canonical-home registry, gate stack

## signal contract

### Emits
No new tags. The twelve kinds are unchanged on the wire; this card adds a typed constructor and decoder for each, not a new event.
### Invariants
- Each Struct encodes, through `encoding.py`, to the byte-identical JSON the current dict literal produces for the same values — including absent optional keys staying absent (`UNSET`, not `None`).
- The emit sites and readers are not moved in this card (that is stage 4 and stage 10); the old dict path still runs.

## artifact contract

### Files created or modified
- the module holding the twelve lifecycle Structs (home per the canonical-home registry, beside `constants.py`/`types.py`).
- `tests/test_lifecycle_structs_366.py`.
### Content assertions
- One frozen `Struct` exists for each of the twelve `LIFECYCLE_KINDS`; each names its reserved wire kind.
- For every kind, a representative payload built as today's dict and the same payload built as the Struct encode to identical canonical bytes.
### Command exit codes
- `uv run python -m pytest tests/test_lifecycle_structs_366.py` returns 0.
- `uv run mypy --strict` on the new module returns 0.
- `scripts/ci_local.sh` returns 0 (Supervisor concludes).

## observation contract

`pass_kind: functional`. The contract is byte-identity for every kind.
- For all twelve kinds: encode today's dict and the new Struct through `encoding.py`; assert the bytes are equal. Show the per-kind result (twelve equalities), including one kind with an absent optional field proving `UNSET` keeps it absent where `None` would not.
- Rubber Duck Pass: the twelve kinds are unchanged on the wire; narrate that no tag, payload shape or order changed, only that a typed constructor now exists beside each dict.

## done criteria

Twelve frozen lifecycle Structs exist beside the old code, each encoding to the byte-identical JSON of today's dict for its kind, the `UNSET` case shown; the emit sites and readers are untouched.

## self-review checklist
- [ ] One Struct per lifecycle kind; each names its wire kind.
- [ ] Byte-identity shown for all twelve, including an `UNSET` optional.
- [ ] Emit sites and readers not moved (stage 4/10).
- [ ] `scripts/ci_local.sh` passes.

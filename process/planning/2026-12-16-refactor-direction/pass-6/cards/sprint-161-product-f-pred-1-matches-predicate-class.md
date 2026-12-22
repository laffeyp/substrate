---
id: 161
status: pending
phase: 6
pass_kind: docs
---

# Sprint 161 — product F-PRED-1 matches the Predicate class

## scope

In `docs/specs/product_spec/draft8.md`, replace the **F-PRED-1** bullet (lines 390–404) so Predicates are `Predicate` rule objects over typed context (`Ctx` for Triggers), not host-language callables over `(event, views)`, and so event-kind filtering is on the Trigger's `on`, matching `src/substrate/predicate/predicate.py` and `src/substrate/trigger/trigger.py`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, section `Predicate`
- `src/substrate/predicate/predicate.py`
- `src/substrate/trigger/context.py`
- `src/substrate/trigger/trigger.py`
- `docs/specs/product_spec/draft8.md`

## signal contract

### Emits

None — documentation. Signal contract: none — behavior-preserving.

### Consumes

- the files under `context_files`

### Invariants

- No requirement ID other than F-PRED-1 changes in this card.

## artifact contract

### Files created

- none

### Files modified

- `docs/specs/product_spec/draft8.md`

### Steps

Replace lines 390–404 (the full `- **F-PRED-1**` bullet through the hysteresis sentence) with:

```markdown
- **F-PRED-1** A Predicate is a `Predicate` rule object: a function of
  context that answers yes or no and combines with `&`, `|`, and `~`
  (kernel spec, "Predicate"). A Trigger's `when` holds a `Predicate`
  over `Ctx` — the firing event as `ctx.event`, its sequence and
  producer, View values through `ctx[view]`, and staged Route values
  through `ctx[slot]`. A TerminationPolicy uses a `Predicate` over
  `TermContext`. The Trigger's `on` field names the event Struct
  type(s) that may fire it; the Bus consults only Triggers whose `on`
  matches each append. That filtering is what makes N-PERF-1's stated
  shape achievable, and it is a requirement, not an optimization.
  Budget enforcement (D-9): the writer measures each Predicate call by
  wall-time; a Predicate exceeding the budget accumulates violations,
  and at k consecutive violations (default k=3) it is quarantined via a
  sequenced `substrate.PredicateQuarantined` event. Silent disablement
  is prohibited; enforcement MUST NOT corrupt writer state. The
  accepted, documented limitation: a first stall cannot be aborted — a
  runaway Predicate holds the writer for its own duration, bounded
  thereafter by hysteresis.
```

### Content assertions

- `sh -c "grep -A2 'F-PRED-1' docs/specs/product_spec/draft8.md | grep -q 'Predicate rule object'"` returns 0.
- `sh -c "! grep -n 'host-language callables over (event' docs/specs/product_spec/draft8.md"` returns 0 (C11a: this grep must fail on `28293b02`, where line 390 still holds the old text).
- `sh -c "test \$(grep -c '^- \*\*F-PRED-1\*\*' docs/specs/product_spec/draft8.md) -eq 1"` returns 0.

### Command exit codes

No Python files change: no ruff or pytest (C8 for this repository on Markdown-only cards).

## observation contract

None — documentation only.

## done criteria

F-PRED-1 in draft8 describes the `Predicate` class and Trigger `on` filtering; the old callable-over-`(event, views)` wording is gone from normative requirements.

## notes

- `docs/specs/kernel_spec/v17.md` decision 5 is amended in deck docs-specs-technical (card in group 131–160).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; observation contract stated none.
- [x] Sprint sweet spot: one file, one concept.
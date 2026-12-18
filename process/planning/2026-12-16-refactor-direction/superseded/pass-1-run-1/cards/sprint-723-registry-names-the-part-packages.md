# Sprint 723 — the canonical home registry names the part packages' modules

```yaml
---
id: 723
status: pending
phase: 1
pass_kind: docs
---
```

Kind: retarget (a document's references to moved files). Written against substrate `61e620a5` as cards 700–722 leave the tree; this card's file, `process/WORKING_AGREEMENT.md`, no earlier card changes.

## scope

In `process/WORKING_AGREEMENT.md`, the canonical home registry (hard rule 7), nine rows name a file that cards 700–722 move or split: lines 59, 61, 68, 69, 70, 88, 116, 117 and 126. Each path is replaced by the private module that now holds the names the row lists. The property to check: no row of the file names `substrate/event.py`, `bus.py`, `trigger.py`, `view.py`, `producer.py`, `route.py` or `predicate.py`, nor `substrate/kernel/envelope.py` or `substrate/kernel/bus.py`, and every path the nine rows now name exists.

## prerequisites

- 700–722 (every path written below exists)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `process/WORKING_AGREEMENT.md`

## signal contract

### Emits

None — documentation. No tag in `process/signals/current.json` changes.

### Consumes

- `process/WORKING_AGREEMENT.md`

### Invariants

- `process/signals/current.json` is not modified.
- Only the nine replacements below change the file; every other row and section is unchanged.
- `docs/api.md` is not changed: it names no file of the seven parts (deck inventory, concern 6).

## artifact contract

### Files created

- none

### Files modified

- `process/WORKING_AGREEMENT.md`

### Steps

Each old text occurs once in the file (`grep -cF` prints `1` for each at `61e620a5`).

1. Line 59 (the Event row). Old: `` | `substrate/kernel/envelope.py` | `` — New: `` | `substrate/event/_event.py`; `Subscription` in `substrate/event/_subscription.py` | ``
2. Line 61 (the typed declaration row). Old: `` `substrate/{producer,view,predicate,trigger,route,names}.py`, `substrate/topology/definition.py` `` — New: `` `substrate/producer/_producer.py`, `substrate/view/_view.py`, `substrate/predicate/_predicate.py`, `substrate/trigger/_trigger.py`, `substrate/trigger/_context.py`, `substrate/route/_route.py`, `substrate/route/_slot.py`, `substrate/names.py`, `substrate/topology/definition.py` ``
3. Line 68 (the Bus row). Old: `` `substrate/kernel/bus.py` `` — New: `` `substrate/bus/_bus.py` ``
4. Line 69 (firing policies). Old: `` | `substrate/trigger.py` | Tech §10. | `` — New: `` | `substrate/trigger/_firing_policy.py` | Tech §10. | ``
5. Line 70 (standard Views). Old: `` | `substrate/view.py` | F-VIEW-2. `` — New: `` | `substrate/view/_standard_views.py` | F-VIEW-2. ``
6. Line 88 (`on_failure`). Old: `` | `substrate/producer.py` | Writes no state (B3). `` — New: `` | `substrate/producer/_on_failure.py` | Writes no state (B3). ``
7. Line 116 (the kind vocabulary). Old: `` | `substrate/event.py` | Writes no state (B1). | `` — New: `` | `substrate/event/_kind_vocabulary.py` | Writes no state (B1). | ``
8. Line 117 (the naming rule, its notes). Old: `` `TriggerId` and `always` in `substrate/trigger.py`, `ProducerKind` in `substrate/producer.py`, `RouteId` in `substrate/route.py`, `ViewName` in `substrate/view.py`. `` — New: `` `TriggerId` and `always` in `substrate/trigger/_trigger.py`, `ProducerKind` in `substrate/producer/_producer.py`, `RouteId` in `substrate/route/_route.py`, `ViewName` in `substrate/view/_view.py`. ``
9. Line 126 (the Protocols the runtime drives). Old: `` | `substrate/producer.py` (`ProducerShape`, `EmbeddedShape`, `ProducerFactory`), `substrate/view.py` (`ViewShape`), `substrate/trigger.py` (`TriggerContext`) | `` — New: `` | `substrate/producer/_shapes.py` (`ProducerShape`, `EmbeddedShape`, `ProducerFactory`), `substrate/view/_view_shape.py` (`ViewShape`), `substrate/trigger/_context.py` (`TriggerContext`) | ``

In each step the outer double backticks delimit the text; the text itself starts and ends with the characters inside them, single backticks included.

### Content assertions

- `sh -c "! grep -nE 'substrate/(event|bus|trigger|view|producer|route|predicate)\.py|substrate/\{producer|substrate/kernel/(envelope|bus)\.py' process/WORKING_AGREEMENT.md"` returns 0.
- `sh -c "for p in event/_event event/_subscription event/_kind_vocabulary producer/_producer producer/_shapes producer/_on_failure view/_view view/_view_shape view/_standard_views predicate/_predicate trigger/_trigger trigger/_context trigger/_firing_policy route/_route route/_slot bus/_bus; do grep -qF \"substrate/\$p.py\" process/WORKING_AGREEMENT.md && test -f src/substrate/\$p.py || exit 1; done"` returns 0 (each module the rows name is in the file and exists).
- `sh -c "test \$(git diff --numstat -- process/WORKING_AGREEMENT.md | cut -f1) -eq 9"` returns 0 (nine lines changed).

### Command exit codes

- `git diff --check -- process/WORKING_AGREEMENT.md` returns 0.

No Python file changes, so no ruff, mypy or test command applies (checklist C8).

## observation contract

- None: documentation only. The registry is read by card writers before they place code (hard rule 7).

## done criteria

The registry rows for the seven parts name the private modules that hold each listed name, and every assertion above returns 0.

## notes

- Deck `DECK-layout-parts.md`, "Registry rows". Rows 59 and 68 named `substrate/kernel/envelope.py` and `substrate/kernel/bus.py`, paths that did not exist at `61e620a5` either; they are the rows of the Event and the Bus, whose code these cards move, so they are corrected with the rest.
- `substrate/names.py` in row 61 is not moved by this step (the brief keeps `names.py`; a later step moves it).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is stated as none.
- [x] Sprint sweet spot honored: 1 file, one concept.

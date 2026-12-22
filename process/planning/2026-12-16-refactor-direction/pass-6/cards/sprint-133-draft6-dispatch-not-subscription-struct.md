---
id: 133
status: pending
phase: 6
pass_kind: docs
---

# Sprint 133 — draft6 dispatch index, not Subscription struct

## scope

`docs/specs/technical_spec/draft6.md` §6.5 and the append-cycle step that names the index describe `Dispatch` tables built from each View, Trigger, and Route listener's `kinds` and `producers`, not a separate `Subscription` registration object.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/bus/dispatch.py`
- `src/substrate/bus/open_bus.py`
- `src/substrate/view/view.py`
- `docs/specs/technical_spec/draft6.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- files under `context_files`

### Invariants

- Only `docs/specs/technical_spec/draft6.md` changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/specs/technical_spec/draft6.md`

### Edits

1. **§6.2 step 3** (lines 520–522). Old:

```markdown
3. **Update Views.** Look up `by_kind[e.kind]` and
   `by_producer[e.producer]` in the subscription index; call
   `view.update(e)` on each match. Synchronous.
```

New:

```markdown
3. **Update Views.** Ask the view `Dispatch` which Views `e` reaches
   (`by_kind` and `by_producer` tables built from each View's `kinds`
   and `producers` at Bus open); call `view.update(e)` on each match.
   Synchronous.
```

2. **§6.5 heading and body** (lines 588–595). Replace the subsection with:

```markdown
### 6.5 Dispatch tables *(normative)*

At Bus open the runtime builds one `Dispatch` per listener family:
Views, Routes, and firing Triggers. Each `Dispatch` holds
`by_kind: dict[str, list[index]]` and `by_producer: dict[str, list[index]]`
built from every part's declared `kinds` and `producers` frozensets
(immutable for the run). Lookup per event is two dict gets plus
iteration over actual matches — O(matches), not O(registered).
Every View, Trigger, and Route must listen to at least one kind or
Producer; an empty listener is a registration error.
```

### Content assertions

- `git grep -n 'subscription index' docs/specs/technical_spec/draft6.md` exits 1
- `git grep -n '### 6.5 Dispatch tables' docs/specs/technical_spec/draft6.md` exits 0
- `git grep -n 'by_kind' docs/specs/technical_spec/draft6.md` exits 0

### Command exit codes

- none (Markdown only)

## observation contract

- omitted

## done criteria

§6.5 matches `substrate.bus.dispatch.Dispatch` and the open Bus setup in `open_bus.py`.

## notes

RunStarted manifest `subscription` field on triggers (list of kind strings) is unchanged — it is wire metadata, not the removed `Subscription` Struct.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context includes `dispatch.py` (rule 12).
- [x] Signal contract: none — behavior-preserving.
- [x] Gradable assertions.
- [x] One file, one concept.
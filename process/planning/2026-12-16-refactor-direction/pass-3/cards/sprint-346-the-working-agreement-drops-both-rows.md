---
id: 346
status: pending
phase: 3
pass_kind: docs
---

# Sprint 346 — the registry of homes drops `Subscription` and `ViewShape`

## scope

In `process/WORKING_AGREEMENT.md` the row of the Event loses `Subscription`, the row of the standard Views says how the deprecated projections name what they listen to, and the row of `ViewShape` goes.

## prerequisites

- 342 (removes `ViewShape`)
- 345 (removes `Subscription`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/WORKING_AGREEMENT.md`

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- No other row changes.

## artifact contract

### Files created

- none

### Files modified

- `process/WORKING_AGREEMENT.md`

### Edits

**`process/WORKING_AGREEMENT.md`**, line 59. Old:

```markdown
| `Event`, `BlobRef`, `ProducerRef`, `Subscription` | `substrate/event/event.py` | Frozen msgspec Structs; `Event` is the one form of an event inside the library, and its six fields are those of a frame (tech §3.4). A frame becomes an Event by `msgspec.convert(frame, Event)`. `Subscription` is deprecated; only the old form of a View uses it. Writes no state. |
```

New:

```markdown
| `Event`, `BlobRef`, `ProducerRef` | `substrate/event/event.py` | Frozen msgspec Structs; `Event` is the one form of an event inside the library, and its six fields are those of a frame (tech §3.4). A frame becomes an Event by `msgspec.convert(frame, Event)`. Writes no state. |
```

**`process/WORKING_AGREEMENT.md`**, line 70. Old:

```markdown
| `substrate/view/standard.py` | F-VIEW-2. Each function returns a `View` with its own fold. |
```

New:

```markdown
| `substrate/view/standard.py` | F-VIEW-2. Each function returns a `View` with its own fold. A projection, which the old form of a View makes, names what it listens to with `kinds` and `producers`; pass 6 removes both. |
```

**`process/WORKING_AGREEMENT.md`**, line 128, removed. Old:

```markdown
| `ViewShape`, the projection that the old form of a View makes | `substrate/view/view.py` | Writes no state; pass 6 removes it. |
```

### Content assertions

- `sh -c '! grep -nwE "Subscription|ViewShape" process/WORKING_AGREEMENT.md'`
- `sh -c 'test "$(wc -l < process/WORKING_AGREEMENT.md)" -eq 414'`

### Command exit codes

- `git diff --check` returns 0

## observation contract

None; the card changes a document.

## rules

- 11: the registry names one home for each thing that exists.

## done criteria

The registry names no class that is gone.

## notes

The old block of line 70 is the end of that row; its first cell, with the names of the Views, does not change. The change is three rows, so no copy goes to `process/archive/`: the file asks for one at "a large change".

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

---
id: 034
status: pending
phase: 2
pass_kind: docs
---

# Sprint 034 — the architecture page names what the code has

## scope

`docs/architecture/topology-and-runtime.md` names `event/lifecycle.py` as the home of the lifecycle events and `write_event` as the method that numbers and writes an event.

## prerequisites

- 002 (creates `event/lifecycle.py`)
- 030 (removes `append_envelope`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/architecture/topology-and-runtime.md`
- `src/substrate/bus/bus.py`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- Nothing else on the page changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/architecture/topology-and-runtime.md`

### Edits

**`docs/architecture/topology-and-runtime.md`**, line 12. Old:

```
| Event | Immutable envelope around a typed payload, with sequence and producer identity | `event/event.py`; the lifecycle kinds in `event/kinds.py` |
```

New:

```
| Event | Immutable record of one payload, with its sequence and producer identity | `event/event.py`; the lifecycle events in `event/lifecycle.py`, their kinds in `event/kinds.py` |
```

**`docs/architecture/topology-and-runtime.md`**, lines 43–44. Old:

```
3. `Bus.run_writer_loop` consumes pending work. `process_event` resolves its payload and
   calls `append_event`; `append_envelope` assigns the next sequence and writes the record.
```

New:

```
3. `Bus.run_writer_loop` consumes pending work. `process_event` resolves its payload and
   calls `append_event`; `write_event` assigns the next sequence and writes the record.
```

### Content assertions

- `sh -c '! grep -n "append_envelope" docs/architecture/topology-and-runtime.md'`
- `grep -q "def write_event" src/substrate/bus/bus.py`

### Command exit codes

- `test -f src/substrate/event/lifecycle.py` returns 0

## observation contract

None; the card changes a document.

## rules

- 16: the page states the code's one name for the method and the module.

## done criteria

The page names no method the Bus does not have.

## notes

`git grep` finds no other page under `docs/` that names `append_envelope`, `build_envelope` or `lifecycle_events`. `docs/architecture/public-api-migration.md:25` maps an old module to `event/event.py`, which is still true.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

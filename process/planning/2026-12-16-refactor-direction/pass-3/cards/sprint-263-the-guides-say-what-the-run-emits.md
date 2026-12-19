---
id: 263
status: pending
phase: 3
pass_kind: docs
---

# Sprint 263 — the API page and the tutorial say that a lifecycle event needs no Producer

## scope

`docs/api.md`, in the section of `Topology`, and `docs/tutorial.md`, in its list of what the constructor refuses, say that the run itself emits the lifecycle events, so a Trigger or a Route may be on one though no Producer declares it.

## prerequisites

- 158, 245 (change the section in `docs/api.md`)
- 233 (changes the line in `docs/tutorial.md`)
- 261 (makes it so)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/topology.py`, `_refuse_unconnected`
- `docs/api.md`
- `docs/tutorial.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No heading of `docs/api.md` changes, so `tests/test_public_api.py` holds.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`
- `docs/tutorial.md`

### Edits

**`docs/api.md`**, in the section of `Topology`, as card 158 writes it, in the middle of the line. Old:

```
and for a Trigger or Route on an event no Producer emits. One without an initial Producer
```

New:

```
and for a Trigger or Route on an event no Producer emits. The run itself emits the lifecycle events, such as `ProducerFailed`, so a Trigger or Route may be on one of those in any Topology. One without an initial Producer
```

**`docs/tutorial.md`**, line 59, as card 233 leaves it, in the middle of the line. Old:

```
a Trigger or Route on a kind no Producer emits. One without `initial`
```

New:

```
a Trigger or Route on a kind that neither a Producer nor the run itself emits. One without `initial`
```

### Content assertions

- `grep -qF "The run itself emits the lifecycle events" docs/api.md`
- `grep -qF "neither a Producer nor the run itself emits" docs/tutorial.md`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/test_guides_import.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 17: both pages use the library's word, lifecycle event, or say what it is.

## done criteria

Both pages describe what the constructor refuses after card 261.

## notes

`docs/adding-a-topology.md` says "a kind nothing emits" after card 233, which stays true.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

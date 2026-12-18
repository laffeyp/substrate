# Sprint 462 — the two architecture documents name the final tree

---
id: 462
status: pending
phase: 1
pass_kind: docs
---

## scope

`docs/architecture/public-api-migration.md` and `docs/architecture/topology-and-runtime.md` name `bus.py`, `event.py`, `route.py` and `_support/`, which pass 1 moved or removed. Each line takes the new path. The checkable property: neither document names `_support` or a module path that does not exist under `src/substrate/`.

## prerequisites

- 011, 022, 033 (the three packages), 460 (`_support/` is gone)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `docs/architecture/public-api-migration.md`
- `docs/architecture/topology-and-runtime.md`

## signal contract

### Emits

- none — documentation

### Consumes

- the context files

### Invariants

- only the lines below change

## artifact contract

### Files created

- none

### Files modified

- `docs/architecture/public-api-migration.md`
- `docs/architecture/topology-and-runtime.md`

### Edits

**`docs/architecture/public-api-migration.md`**

Lines 19–21, old:

```text
Do not import `_support` or infer a callable from a same-named child module. For example,
`from substrate import replay` imports the operation; `substrate.record.replay` is its
implementation module.
```

New:

```text
Do not infer a callable from a same-named child module. For example,
`from substrate import replay` imports the operation; `substrate.record.replay` is its
implementation module.
```

Lines 25–26, old:

```text
| `kernel/envelope.py` | `event.py` |
| `kernel/bus.py` | `bus.py` |
```

New:

```text
| `kernel/envelope.py` | `event/event.py` |
| `kernel/bus.py` | `bus/bus.py` |
```

**`docs/architecture/topology-and-runtime.md`**

Line 12, old:

```text
| Event | Immutable envelope around a typed payload, with sequence and producer identity | `event.py` |
```

New:

```text
| Event | Immutable envelope around a typed payload, with sequence and producer identity | `event/event.py`; the lifecycle kinds in `event/kinds.py` |
```

Line 14, old:

```text
| Bus | Admission, serial append, projections, routes and trigger evaluation | `bus.py` |
```

New:

```text
| Bus | Admission, serial append, projections, routes and trigger evaluation | `bus/bus.py` |
```

Line 19, old:

```text
| Route | Stage a value derived from an event for later producer input | `route.py` |
```

New:

```text
| Route | Stage a value derived from an event for later producer input | `route/route.py` |
```

Lines 30–31, old:

```text
views under `view/`, and record projections under `record/projections/`. `_support/` is private
implementation support, not a consumer API.
```

New:

```text
views under `view/`, and record projections under `record/projections/`. Three modules at the top
are shared by several concepts: `exceptions.py`, `encoding.py` and `utils.py`.
```

### Content assertions

Each returns 0.

- `sh -c '! grep -nE "_support|\`(bus|event|route)\.py\`" docs/architecture/public-api-migration.md docs/architecture/topology-and-runtime.md'`
- `test -f src/substrate/event/event.py`
- `test -f src/substrate/event/kinds.py`
- `test -f src/substrate/bus/bus.py`
- `test -f src/substrate/route/route.py`
- `test -f src/substrate/encoding.py`

### Command exit codes

- `git diff --check` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

Both documents name the modules as they stand.

## notes

The "Former source owner" column of the migration table names the paths before this layout and stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

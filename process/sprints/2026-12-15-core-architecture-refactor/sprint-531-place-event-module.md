# Sprint 531 — place `event` module file into `event/event.py`

```yaml
---
id: 531
status: pending
phase: core-architecture-refactor (E1a place)
pass_kind: architecture
depends_on: [530]
plan: MODULE-MOVES.tsv row substrate/event → event.event; PLACE-QUEUE-2026-12-15 §E1a
---
```

## scope

Relocate the implementation of top-level `src/substrate/event.py` to `src/substrate/event/event.py` and replace the root `event.py` with a shim that re-exports the same public names. No signature or behavior change. No importer edits outside these two paths.

## prerequisites

- 530

## context_files

- `../sdd-kit-k2-beta/BUILDER.md`
- `process/WORKING_AGREEMENT.md`
- `process/planning/2026-12-14-core-architecture-refactor/PLACE-QUEUE-2026-12-15.md`
- `process/planning/2026-12-14-core-architecture-refactor/final-state-r3/MODULE-MOVES.tsv` (row `event` → `event.event`)
- `process/planning/2026-12-14-core-architecture-refactor/final-state-r3/TREE.md`
- `src/substrate/event.py` (read in full)

## signal contract

### Emits

No new vocabulary tags.

### Invariants

- `from substrate.event import ProducerRef` (and every name previously exported from root `event.py`) still works via the shim.
- Byte-level behavior of structs and helpers unchanged aside from import path inside the moved file.

## artifact contract

### Files created

- `src/substrate/event/event.py` (relocated body of former `event.py`)

### Files modified

- `src/substrate/event.py` (shim re-exporting `substrate.event.event`)

### Content assertions

- `test -f src/substrate/event/event.py`
- `grep -q 'class ProducerRef' src/substrate/event/event.py`
- Root `src/substrate/event.py` is only a re-export shim (no duplicate class bodies).

### Command exit codes

In the implementation worktree:

- `uv run --locked --extra dev python -m compileall -q src/substrate/event.py src/substrate/event/event.py` returns 0.
- `uv run --locked --extra dev python -c "from substrate.event import ProducerRef, BlobRef"` returns 0.

## observation contract

Run `uv run --locked --extra dev python -c "import substrate.event as e; import substrate.event.event as ev; assert e.ProducerRef is ev.ProducerRef"` and record pass/fail.

## notes

Package `event/__init__.py` is intentionally omitted here; root `event.py` remains the compatibility entry until a later export card. Do not start `_support.kinds` → `event.kinds` (sprint 535) until this collision is resolved.
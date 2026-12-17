# Sprint 033 — `bus.py` and `event.py` open with one plain sentence

```yaml
---
id: 033
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `2f3fb7fc` as sprint 002 leaves it.

## scope

Replace the module docstring of `src/substrate/bus.py` (26 lines) and of `src/substrate/event.py` (8 lines) with one plain sentence each, saying what the file holds. The property to check: each docstring is one line and cites no stage, sprint, section mark, round, decision or amendment.

## prerequisites

- 002 (`event.py` holds the kind vocabulary its new sentence names)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/bus.py`, lines 1–30
- `src/substrate/event.py`, lines 1–14

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change; no statement, and no NOTE comment (one in `bus.py`, two in `event.py`), is touched.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/bus.py`
- `src/substrate/event.py`

### Steps

1. In `src/substrate/bus.py`, replace lines 3–28 (from `"""The Bus — the specification's central object (technical §6.1, §6.2, §8).` to the line holding only `"""`) with this one line:

```python
"""The Bus: the single writer that admits events, orders them, and runs the append cycle."""
```

2. In `src/substrate/event.py`, replace lines 3–10 (from `"""The on-disk envelope and its sub-structures — the canonical home for the` to the line holding only `"""`) with this one line:

```python
"""The Event and the types stored with it, and the names of the reserved lifecycle kinds."""
```

### Content assertions

- `grep -cF '"""The Bus: the single writer that admits events, orders them, and runs the append cycle."""' src/substrate/bus.py` prints `1`.
- `grep -cF '"""The Event and the types stored with it, and the names of the reserved lifecycle kinds."""' src/substrate/event.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- `grep -c '# NOTE:' src/substrate/bus.py` prints `1`; `grep -c '# NOTE:' src/substrate/event.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_event_types.py tests/kernel/test_runtime.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

Both files open with the sentence given, and every command above returns 0.

## notes

- Inventory instances D9 and D10. What the old docstrings recorded about how the code came to be is in the git history of these files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

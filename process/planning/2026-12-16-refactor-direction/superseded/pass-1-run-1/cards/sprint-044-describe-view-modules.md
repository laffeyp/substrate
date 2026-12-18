# Sprint 044 — `view/definition.py` and `view/standard.py` open with one plain sentence

```yaml
---
id: 044
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `2f3fb7fc` as sprint 008 leaves it.

## scope

Replace the module docstring of `src/substrate/view/definition.py` (1 line, with a citation) and of `src/substrate/view/standard.py` (6 lines) with one plain sentence each, saying what the file holds when pass 1 ends. The property to check: each docstring is one line and cites no stage, sprint, section mark, round, decision, amendment or requirement id.

## prerequisites

- 008 (`view/definition.py` holds `ViewShape`, which its new sentence names)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/view/definition.py`
- `src/substrate/view/standard.py`, lines 1–10

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. NOTE 9 (the two comment lines above `class View`) stays word for word where it is.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/definition.py`
- `src/substrate/view/standard.py`

### Steps

1. In `src/substrate/view/definition.py`, replace line 3.

   Old:

```python
"""View handle (r4:908). Split out of declaration.py."""
```

   New:

```python
"""View: the declaration of a projection over the Bus, and the shape of the object it makes."""
```

2. In `src/substrate/view/standard.py`, replace lines 3–8 (from `"""Standard Views — deterministic incremental projections over the bus (F-VIEW-2).` to the line holding only `"""`) with this one line:

```python
"""The standard Views: buffers, counts and latest-value projections over the Bus."""
```

### Content assertions

- `grep -cF '"""View: the declaration of a projection over the Bus, and the shape of the object it makes."""' src/substrate/view/definition.py` prints `1`.
- `grep -cF '"""The standard Views: buffers, counts and latest-value projections over the Bus."""' src/substrate/view/standard.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:|F-VIEW|N-DET', d, re.I)" <path>` returns 0.
- `grep -c '^# NOTE: To me, the view is connected to a bus always' src/substrate/view/definition.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/definition.py src/substrate/view/standard.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/definition.py src/substrate/view/standard.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/view/definition.py src/substrate/view/standard.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/library/test_joins.py tests/record/test_record_sources_agree.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, NOTE 9 is unchanged, and every command above returns 0.

## notes

- Inventory instances D31 and D32.
- The sentence for `view/definition.py` names both forms the file holds today: the `View` declaration and `ViewShape`, the shape of the instance `View.make()` returns. The Architect's comment 9 asks why the two are apart; plan pass 2 makes the View one object, and that card rewrites the sentence with the code.
- Both files move when `view/` is collapsed into `view.py` (deck, remaining cards); one sentence then covers the merged file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

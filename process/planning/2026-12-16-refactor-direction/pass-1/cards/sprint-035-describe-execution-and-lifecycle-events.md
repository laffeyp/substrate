# Sprint 035 — `runtime/execution.py` and `runtime/lifecycle_events.py` open with one plain sentence

```yaml
---
id: 035
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `2f3fb7fc`.

## scope

Replace the module docstring of `src/substrate/runtime/execution.py` (21 lines) and of `src/substrate/runtime/lifecycle_events.py` (38 lines) with one plain sentence each. The property to check: each docstring is one line and cites no stage, sprint, section mark, round, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/execution.py`, lines 1–25
- `src/substrate/runtime/lifecycle_events.py`, lines 1–48

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. NOTE 12, the two comment lines that follow the docstring of `lifecycle_events.py` after two blank lines, stays word for word; the two blank lines between the docstring and the NOTE stay.
- The path `substrate.runtime.lifecycle_events`, which substrate-ui imports, does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/execution.py`
- `src/substrate/runtime/lifecycle_events.py`

### Steps

1. In `src/substrate/runtime/execution.py`, replace lines 3–23 (from `"""The Runtime: run lifecycle, the writer loop, Producer tasks, termination (technical §6, §7).` to the line holding only `"""`) with this one line:

```python
"""The Runtime opens the record of one run, builds its Bus and Producer supervisor, and runs it."""
```

2. In `src/substrate/runtime/lifecycle_events.py`, replace lines 3–40 (from `"""One frozen msgspec Struct per lifecycle kind — the typed form of the twelve` to the line holding only `"""`) with this one line:

```python
"""The twelve lifecycle events as frozen Structs, and the manifest a RunStarted carries."""
```

### Content assertions

- `grep -cF '"""The Runtime opens the record of one run, builds its Bus and Producer supervisor, and runs it."""' src/substrate/runtime/execution.py` prints `1`.
- `grep -cF '"""The twelve lifecycle events as frozen Structs, and the manifest a RunStarted carries."""' src/substrate/runtime/lifecycle_events.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- `grep -c '^# NOTE: This also seems like it could be part of the problem' src/substrate/runtime/lifecycle_events.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/execution.py src/substrate/runtime/lifecycle_events.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/execution.py src/substrate/runtime/lifecycle_events.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/execution.py src/substrate/runtime/lifecycle_events.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_lifecycle_structs.py tests/kernel/test_vocabulary_parity.py tests/kernel/test_runtime.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, NOTE 12 is unchanged, and every command above returns 0.

## notes

- Inventory instances D16 and D17. The plan names the second: "`runtime/lifecycle_events.py`, whose 40 lines describe a stage plan that never completed."
- The sentence for `execution.py` says what the file does when pass 1 ends, not what it should do: the Runtime locks and opens the record, constructs the Bus (line 145) and the `ProducerSupervisor` (line 155), runs the writer loop and closes the record. That the Runtime builds the Bus is what the Architect's comments 1, 3 and 5 reject. Pass 1 changes no behavior, so the sentence states it plainly; the pass-3 card that gives the Topology its Bus and `Topology.run()` rewrites this sentence with the code, and pass 6 removes `Runtime.run` as a public entry.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

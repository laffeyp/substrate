# Sprint 043 — `producer/embedded.py` and `trigger/definition.py` open with one plain sentence

```yaml
---
id: 043
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `2f3fb7fc`.

## scope

Replace the module docstring of `src/substrate/producer/embedded.py` (40 lines) and of `src/substrate/trigger/definition.py` (7 lines) with one plain sentence each, saying what the file holds when pass 1 ends. The property to check: each docstring is one line and cites no stage, sprint, section mark, round, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/embedded.py`, lines 1–50
- `src/substrate/trigger/definition.py`, lines 1–12

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. In `embedded.py`, NOTE 13 (the four comment lines that follow the docstring after one blank line, from `# NOTE: This seems like an idea that's also over complicated.` to `# much simpler.`) stays word for word, with `from __future__ import annotations` directly under it as today.
- `trigger/definition.py` stays importable first and alone (`tests/kernel/test_typed_topology.py`).

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/embedded.py`
- `src/substrate/trigger/definition.py`

### Steps

1. In `src/substrate/producer/embedded.py`, replace lines 3–42 (from `"""Composition — an inner run inside a Producer, as against a sibling record linked by a` to the line holding only `"""`) with this one line:

```python
"""A Producer that runs an inner Runtime at its own record root and yields the exported events."""
```

2. In `src/substrate/trigger/definition.py`, replace lines 3–9 (from `"""Firing policies and cooldowns (kernel §6; technical §10).` to the line holding only `"""`) with this one line:

```python
"""Trigger, the firing policies that admit a firing, and the cooldowns that space firings."""
```

### Content assertions

- `grep -cF '"""A Producer that runs an inner Runtime at its own record root and yields the exported events."""' src/substrate/producer/embedded.py` prints `1`.
- `grep -cF '"""Trigger, the firing policies that admit a firing, and the cooldowns that space firings."""' src/substrate/trigger/definition.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- `grep -c '^# NOTE: This seems like an idea' src/substrate/producer/embedded.py` prints `1`; `grep -c '^# much simpler.$' src/substrate/producer/embedded.py` prints `1`.
- `sh -c "! grep -q 'OPERATOR NOTE' src/substrate/producer/embedded.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/embedded.py src/substrate/trigger/definition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/embedded.py src/substrate/trigger/definition.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/embedded.py src/substrate/trigger/definition.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_composition.py tests/kernel/test_typed_topology.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, NOTE 13 is unchanged, and every command above returns 0.

## notes

- Inventory instances D13 and D30. The plan names the first: "`producer/embedded.py`, with 40 lines restating the spec."
- The old docstring of `embedded.py` holds a paragraph headed "OPERATOR NOTE". It is docstring text written with the code, not one of the Architect's 32 NOTE comments (those open `# NOTE:`), and it goes with the rest of the docstring (deck, Settled 9). What it says, that under sustained outer backpressure the inner record grows on disk at the inner root, stays in the git history of this file.
- The sentence for `embedded.py` says what the file does today: it builds an inner `Runtime` (line 182). The Architect's comment 13 says the inner and outer distinction is probably unnecessary; plan pass 3 replaces it with a Topology run inside a Producer, and that card rewrites the sentence with the code.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

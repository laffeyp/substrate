# Sprint 400 — `topologies/coding_flow/gate.py` and `topologies/coding_flow/task.py` open with one plain sentence

```yaml
---
id: 400
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `fbddbee4`.

## scope

Replace the 14-line module docstring of `src/substrate/topologies/coding_flow/gate.py` and the 9-line module docstring of `src/substrate/topologies/coding_flow/task.py` each with one plain sentence. The property to check: each file has a one-line docstring.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/coding_flow/gate.py`, lines 1–20
- `src/substrate/topologies/coding_flow/task.py`, lines 1–15

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- No statement changes; only the module docstrings. The string constants `_SPEC`, `_TESTS`, `_GOOD` and `_BAD` in `task.py` are not touched.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/coding_flow/gate.py`
- `src/substrate/topologies/coding_flow/task.py`

### Steps

1. In `src/substrate/topologies/coding_flow/gate.py`, replace lines 3–16, from the line that begins `"""The deterministic core of the coding-flow topology: parse a candidate's artifacts, write them to` to the line holding only `"""`, with this one line:

```python
"""The coding flow's gate: run a candidate's files through the gate command in a sandbox."""
```

   Line 17 (blank) and line 18 (`from __future__ import annotations`) stay; they become lines 4 and 5.
2. In `src/substrate/topologies/coding_flow/task.py`, replace lines 3–11, from the line that begins `"""The coding task the flow builds + validates. A task is shape-agnostic: a spec for the drafters, a` to the line holding only `"""`, with this one line:

```python
"""The coding flow's task: a spec, a gate command, fixed files, and the demo key-value store."""
```

   Line 12 (blank) and line 13 (`from __future__ import annotations`) stay; they become lines 4 and 5.

### Content assertions

- `sed -n 3p src/substrate/topologies/coding_flow/gate.py` prints `"""The coding flow's gate: run a candidate's files through the gate command in a sandbox."""`.
- `sed -n 3p src/substrate/topologies/coding_flow/task.py` prints `"""The coding flow's task: a spec, a gate command, fixed files, and the demo key-value store."""`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|wave|§|round [0-9]|finding|#[0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/coding_flow/gate.py src/substrate/topologies/coding_flow/task.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/coding_flow/gate.py src/substrate/topologies/coding_flow/task.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/coding_flow/gate.py src/substrate/topologies/coding_flow/task.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_gate_kills_its_group.py tests/agents/patterns/test_coding_gate_python_home.py tests/agents/patterns/test_coding_flow_declared.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, nothing below the docstrings changes, and every command above returns 0.

## notes

- Inventory instances T-D3 and T-D4 (`DECK-chunk-2-topologies.md`).
- Neither old docstring cites a sprint or a section; both run past one description (concern 5 of `INVENTORY-chunk-1.md`: "runs past one description"). The history they tell (the precursor, prompt-factory) goes, per Settled 9 of `DECK-chunk-1.md`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

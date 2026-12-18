# Sprint 401 — `topologies/coding_flow/__init__.py` and `topologies/tool_loop/topology.py` open with one plain sentence

```yaml
---
id: 401
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `fbddbee4`.

## scope

Replace the 28-line module docstring of `src/substrate/topologies/coding_flow/__init__.py` and the 12-line module docstring of `src/substrate/topologies/tool_loop/topology.py` each with one plain sentence. The property to check: each file has a one-line docstring.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/coding_flow/__init__.py`, lines 1–35
- `src/substrate/topologies/tool_loop/topology.py`, lines 1–20

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- No statement changes; only the module docstrings.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/coding_flow/__init__.py`
- `src/substrate/topologies/tool_loop/topology.py`

### Steps

1. In `src/substrate/topologies/coding_flow/__init__.py`, replace lines 3–30, from the line that begins `"""coding_flow — best-of-N code generation with build-validation and a correction loop.` (it holds the diagram of the seeder, drafter, validator and judge at lines 18–22) to the line holding only `"""`, with this one line:

```python
"""Coding flow as a Topology: best-of-N drafts of code, each validated by a gate command."""
```

   Line 31 (blank) and line 32 (`from __future__ import annotations`) stay; they become lines 4 and 5.
2. In `src/substrate/topologies/tool_loop/topology.py`, replace lines 3–14, from the line `"""The tool-using loop as a frozen Topology: model -> tool -> model, until a FinalAnswer.` to the line holding only `"""`, with this one line:

```python
"""The tool loop as a Topology: model, tool, model, until a FinalAnswer."""
```

   Line 15 (blank) and line 16 (`from __future__ import annotations`) stay; they become lines 4 and 5.

### Content assertions

- `sed -n 3p src/substrate/topologies/coding_flow/__init__.py` prints `"""Coding flow as a Topology: best-of-N drafts of code, each validated by a gate command."""`.
- `sed -n 3p src/substrate/topologies/tool_loop/topology.py` prints `"""The tool loop as a Topology: model, tool, model, until a FinalAnswer."""`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|wave|§|round [0-9]|finding|#[0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/tool_loop/topology.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/tool_loop/topology.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/tool_loop/topology.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_declared.py tests/agents/patterns/test_coding_flow_drafter_failure.py tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, nothing below the docstrings changes, and every command above returns 0.

## notes

- Inventory instances T-D5 and T-D6 (`DECK-chunk-2-topologies.md`).
- `tests/agents/patterns/test_coding_flow.py:208` names the path `topologies/coding_flow/__init__.py`; the path does not change.
- Card 404 changes `coding_flow/__init__.py` next and quotes it as this card leaves it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

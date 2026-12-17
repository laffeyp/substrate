# Sprint 192 — `test_tool_loop.py` and `test_tool_loop_declared.py` open with one plain sentence

```yaml
---
id: 192
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/tool_loop/test_tool_loop.py` (lines 3–8, citing Wave 14) and of `tests/agents/tool_loop/test_tool_loop_declared.py` (lines 3–19, citing sprint 387, stage 5 and card 388) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, wave, round, section mark, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/tool_loop/test_tool_loop.py` (370 lines)
- `tests/agents/tool_loop/test_tool_loop_declared.py` (93 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. Lines 1–2 (the SPDX license line and the copyright line) of each file stay word for word, and so does every line after the docstring.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tool_loop/test_tool_loop.py`
- `tests/agents/tool_loop/test_tool_loop_declared.py`

### Steps

1. In `tests/agents/tool_loop/test_tool_loop.py`, replace lines 3–8 with one line. Line 9 (blank) and line 10 (`import pytest`) stay.

   Old (lines 3–8):

```python
"""Tool-using loop — CI structural + determinism tests (Wave 14).

Covers the three behaviors the loop is built around: the model -> tool -> model chain with the
result fed back in; a failed tool surfacing as a typed observation (not a crash); and the step
budget ending the run on a FinalAnswer rather than a silent stop.
"""
```

   New (line 3):

```python
"""Tests the tool loop: results fed back, failed tools as observations, the step budget."""
```

2. In `tests/agents/tool_loop/test_tool_loop_declared.py`, replace lines 3–19 with one line. Line 20 (blank) and line 21 (`from __future__ import annotations`) stay.

   Old (lines 3–19):

```python
"""Sprint 387 — tool_loop converted from the builder form to a frozen ``Topology``.

Stage 5, group 7. ``tool_loop_topology`` was a ``topo(b)`` builder with author-typed string names
(``model`` / ``tool`` Producer kinds, ``run-tool`` / ``continue`` / ``wrap-up`` Trigger ids, the
``results`` View). It is now a frozen ``Topology`` built from typed parts: the ``model`` Producer
kind derives from its body; the ``tool`` Producer uses the declaration's ``state=`` form (card 388)
so its ``prev_write`` anti-spin guard persists across the run's firings; the ``tool`` kind, the
three Trigger ids and the ``results`` View are pinned to the committed record's names via
``_Vocab``.

The conversion moves only each Producer's ``fingerprint.qualname`` — every factory ``<lambda>``
becomes the body function the declaration composes from (``model`` and ``run_tool``) — so the
committed old->new name map carries exactly those two qualname renames. A fresh CI run of the
converted declaration equals the OLD committed ci_mode record under that map: zero divergences.

The map is committed under ``tests/golden/name_map_tool_loop_387.json``.
"""
```

   New (line 3):

```python
"""Tests that tool_loop is a Topology of typed parts whose CI run matches its record."""
```

### Content assertions

- `grep -cF '"""Tests the tool loop: results fed back, failed tools as observations, the step budget."""' tests/agents/tool_loop/test_tool_loop.py` prints `1`.
- `grep -cF '"""Tests that tool_loop is a Topology of typed parts whose CI run matches its record."""' tests/agents/tool_loop/test_tool_loop_declared.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|wave|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, and every command above returns 0.

## notes

- Gap-B list entries 77 and 78.
- Neither file holds a NOTE comment. Cards 067 and 068 name these files only as tests they run; they change `src/substrate/topologies/tool_loop/tool_runner.py`, `src/substrate/topologies/tool_loop/topology.py` and two other source files. No card of 054–108 changes either file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 190 — `test_coding_flow_declared.py` and `test_coding_flow_drafter_failure.py` open with one plain sentence

```yaml
---
id: 190
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/patterns/test_coding_flow_declared.py` (lines 3–8, citing sprint 382 and naming `tests/agents/patterns/test_coding_flow.py`) and of `tests/agents/patterns/test_coding_flow_drafter_failure.py` (lines 3–10, citing sprint 456) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, round, section mark, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/patterns/test_coding_flow_declared.py` (23 lines)
- `tests/agents/patterns/test_coding_flow_drafter_failure.py` (55 lines)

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

- `tests/agents/patterns/test_coding_flow_declared.py`
- `tests/agents/patterns/test_coding_flow_drafter_failure.py`

### Steps

1. In `tests/agents/patterns/test_coding_flow_declared.py`, replace lines 3–8 with one line. Line 9 (blank) and line 10 (`from __future__ import annotations`) stay.

   Old (lines 3–8):

```python
"""Sprint 382 — coding_flow is a frozen ``Topology`` composing ``best_of_n_fragment``.

coding_flow has no committed `ci_mode` record; its multi-candidate OUTCOME behaviour is covered by
`tests/agents/patterns/test_coding_flow.py`. The four Producer kinds, three Trigger ids and the
`verdicts` View are pinned to the committed names.
"""
```

   New (line 3):

```python
"""Tests that coding_flow is a Topology with its committed producer kinds, triggers and view."""
```

2. In `tests/agents/patterns/test_coding_flow_drafter_failure.py`, replace lines 3–10 with one line. Line 11 (blank) and line 12 (`from __future__ import annotations`) stay.

   Old (lines 3–10):

```python
"""Characterization of the coding_flow drafter failure output (sprint 456).

Pins, at the body level, the exact event sequence the body yields when its model call raises, and
when it succeeds. Written against the old inline-catch body FIRST; the `on_failure`-wrapped body
must reproduce the same events. A failing call yields NO ModelUsage: the usage yield sits after a
successful `respond`. coding_flow names the failure by `describe_error(exc)` (type, message, cause
chain).
"""
```

   New (line 3):

```python
"""Tests the events the coding_flow drafter yields when its model call fails or succeeds."""
```

### Content assertions

- `grep -cF '"""Tests that coding_flow is a Topology with its committed producer kinds, triggers and view."""' tests/agents/patterns/test_coding_flow_declared.py` prints `1`.
- `grep -cF '"""Tests the events the coding_flow drafter yields when its model call fails or succeeds."""' tests/agents/patterns/test_coding_flow_drafter_failure.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:|tests/', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_coding_flow_declared.py tests/agents/patterns/test_coding_flow_drafter_failure.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_coding_flow_declared.py tests/agents/patterns/test_coding_flow_drafter_failure.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_coding_flow_declared.py tests/agents/patterns/test_coding_flow_drafter_failure.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, and every command above returns 0.

## notes

- Gap-B list entries 73 and 74.
- Neither file holds a NOTE comment. Card 067 names both files only as tests it runs; it changes `src/substrate/topologies/coding_flow/__init__.py` and `src/substrate/topologies/tool_loop/tool_runner.py`. No card of 054–108 changes either file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

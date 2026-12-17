# Sprint 189 — `test_code_review_declared.py` and `test_code_review_golden_master.py` open with one plain sentence

```yaml
---
id: 189
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/patterns/test_code_review_declared.py` (lines 3–14, citing sprint 379, stage 5 and card 359) and of `tests/agents/patterns/test_code_review_golden_master.py` (line 3, citing sprint 360) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, round, section mark, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/patterns/test_code_review_declared.py` (53 lines)
- `tests/agents/patterns/test_code_review_golden_master.py` (28 lines)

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

- `tests/agents/patterns/test_code_review_declared.py`
- `tests/agents/patterns/test_code_review_golden_master.py`

### Steps

1. In `tests/agents/patterns/test_code_review_declared.py`, replace lines 3–14 with one line. Line 15 (blank) and line 16 (`from __future__ import annotations`) stay.

   Old (lines 3–14):

```python
"""Sprint 379 — code_review converted to a frozen ``Topology`` declaration.

Stage 5, group 4 of the substrate refactor. The topology has a committed ``ci_mode`` record, so the
equivalence compares a fresh CI run of the converted declaration against the OLD committed record
under a committed old->new derived-name map (card 359's ``all_divergences``): the only differences
the conversion introduces are ``fingerprint.qualname`` (the factory ``<lambda>`` becomes the body
function it returned), all carried by the map. The reviewer kinds (``reviewer-<role>``), the
``judge`` kind, the ``critiques`` View and the ``adjudicate`` Trigger id are unchanged, so the map
carries only the qualnames.

The map is committed under ``tests/golden/name_map_code_review_379.json``.
"""
```

   New (line 3):

```python
"""Tests that a CI run of the code_review declaration matches its record under a name map."""
```

2. In `tests/agents/patterns/test_code_review_golden_master.py`, replace line 3. Line 4 (blank) and line 5 (`from __future__ import annotations`) stay.

   Old (line 3):

```python
"""Sprint 360 — a fresh CI-mode run of the code_review pattern matches its committed record."""
```

   New (line 3):

```python
"""Tests that a fresh CI-mode run of the code_review pattern matches its committed record."""
```

### Content assertions

- `grep -cF '"""Tests that a CI run of the code_review declaration matches its record under a name map."""' tests/agents/patterns/test_code_review_declared.py` prints `1`.
- `grep -cF '"""Tests that a fresh CI-mode run of the code_review pattern matches its committed record."""' tests/agents/patterns/test_code_review_golden_master.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_golden_master.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_golden_master.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_golden_master.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, and every command above returns 0.

## notes

- Gap-B list entries 71 and 72.
- Neither file holds a NOTE comment. Card 066 names both files only as tests it runs; no card of 054–108 changes either file.
- The file name `tests/golden/name_map_code_review_379.json` stays in the code (line 30 builds it from the stem); only the docstring's mention of it goes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

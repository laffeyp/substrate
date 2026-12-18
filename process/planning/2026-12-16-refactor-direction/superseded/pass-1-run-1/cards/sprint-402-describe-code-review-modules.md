# Sprint 402 — `topologies/code_review/__init__.py` and `topologies/code_review/ci_configuration.py` open with one plain sentence

```yaml
---
id: 402
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `fbddbee4`.

## scope

Replace the 18-line module docstring of `src/substrate/topologies/code_review/__init__.py` and the 4-line module docstring of `src/substrate/topologies/code_review/ci_configuration.py` each with one plain sentence. The property to check: each file has a one-line docstring that cites no sprint or section mark.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/code_review/__init__.py`, lines 1–25
- `src/substrate/topologies/code_review/ci_configuration.py`, all 27 lines

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- No statement changes; only the module docstrings. `RECORD` and `ci_configuration` in `ci_configuration.py` are unchanged, so the committed record `src/substrate/topologies/code_review/records/ci_mode.record` still matches.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/code_review/__init__.py`
- `src/substrate/topologies/code_review/ci_configuration.py`

### Steps

1. In `src/substrate/topologies/code_review/__init__.py`, replace lines 3–20, from the line `"""Code review topology — N-LLM ensemble with role-distinct system prompts (Sprint 130).` to the line holding only `"""`, with this one line:

```python
"""Code review as a Topology: role reviewers in parallel, and a judge once a quorum critiques."""
```

   Line 21 (blank) and line 22 (`from __future__ import annotations`) stay; they become lines 4 and 5.
2. In `src/substrate/topologies/code_review/ci_configuration.py`, replace lines 3–6, from the line `"""The CI configuration of the code_review pattern: deterministic reviewers and judge, no network.` to the line holding only `"""`, with this one line:

```python
"""The CI configuration of the code review topology, and the path of the record it regenerates."""
```

   Line 7 (blank) and line 8 (`from __future__ import annotations`) stay; they become lines 4 and 5.

### Content assertions

- `sed -n 3p src/substrate/topologies/code_review/__init__.py` prints `"""Code review as a Topology: role reviewers in parallel, and a judge once a quorum critiques."""`.
- `sed -n 3p src/substrate/topologies/code_review/ci_configuration.py` prints `"""The CI configuration of the code review topology, and the path of the record it regenerates."""`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|wave|§|round [0-9]|finding|#[0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/code_review/__init__.py src/substrate/topologies/code_review/ci_configuration.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/code_review/__init__.py src/substrate/topologies/code_review/ci_configuration.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/code_review/__init__.py src/substrate/topologies/code_review/ci_configuration.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_code_review_join.py tests/examples/test_topology_pressure.py -q`

## observation contract

- No record changes by design; `tests/agents/patterns/test_code_review_golden_master.py` compares the committed record above. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, nothing below the docstrings changes, and every command above returns 0.

## notes

- Inventory instances T-D7 and T-D8 (`DECK-chunk-2-topologies.md`).
- The old `__init__.py` text cites "Sprint 130", "the §8 discipline" and "R-1"; per Settled 9 of `DECK-chunk-1.md` they go.
- Cards 403 and 405 change `code_review/__init__.py` next and quote it as this card leaves it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 399 — `topologies/best_of_n/__init__.py` and `topologies/best_of_n/contracts.py` open with one plain sentence

```yaml
---
id: 399
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `fbddbee4`.

## scope

Replace the 25-line module docstring of `src/substrate/topologies/best_of_n/__init__.py` and the 10-line module docstring of `src/substrate/topologies/best_of_n/contracts.py` each with one plain sentence. The property to check: each file has a one-line docstring that cites no stage, sprint, wave, section mark, round, finding, review number, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/best_of_n/__init__.py`, lines 1–30
- `src/substrate/topologies/best_of_n/contracts.py`, lines 1–15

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

- `src/substrate/topologies/best_of_n/__init__.py`
- `src/substrate/topologies/best_of_n/contracts.py`

### Steps

1. In `src/substrate/topologies/best_of_n/__init__.py`, replace lines 3–27, from the line that begins `"""best_of_n — the reusable best-of-N + correction loop (Wave-0 shared sub-topology).` to the line holding only `"""`, with this one line:

```python
"""The best-of-N loop as a Fragment: N drafts, a caller's validator, and a judge per round."""
```

   Line 28 (blank) and line 29 (`from __future__ import annotations`) stay; they become lines 4 and 5.
2. In `src/substrate/topologies/best_of_n/contracts.py`, replace lines 3–12, from the line that begins `"""The shared best-of-N + correction record contract — the loop's vocabulary, in its CANONICAL home.` to the line holding only `"""`, with this one line:

```python
"""The best-of-N loop's event kinds: Draft, Candidate, Verdict, Solved and Exhausted."""
```

   Line 13 (blank) and line 14 (`from __future__ import annotations`) stay; they become lines 4 and 5.

### Content assertions

- `sed -n 3p src/substrate/topologies/best_of_n/__init__.py` prints `"""The best-of-N loop as a Fragment: N drafts, a caller's validator, and a judge per round."""`.
- `sed -n 3p src/substrate/topologies/best_of_n/contracts.py` prints `"""The best-of-N loop's event kinds: Draft, Candidate, Verdict, Solved and Exhausted."""`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|wave|§|round [0-9]|finding|#[0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- `sed -n 5p src/substrate/topologies/best_of_n/__init__.py` prints `from __future__ import annotations`, and so does `sed -n 5p src/substrate/topologies/best_of_n/contracts.py`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/best_of_n/contracts.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/best_of_n/contracts.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/best_of_n/contracts.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_best_of_n_join.py research/tests/swebench/solver/test_swebench_repair.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, nothing below the docstrings changes, and every command above returns 0.

## notes

- Inventory instances T-D1 and T-D2 (`DECK-chunk-2-topologies.md`).
- The old texts cite "Wave-0", "finding #42", "KIT_DIARY finding 12", "#43", "review #61" and "#22"; their reasons belong in commit history, not in the file (Settled 9 of `DECK-chunk-1.md`).
- Card 403 changes `best_of_n/__init__.py` next and quotes it as this card leaves it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

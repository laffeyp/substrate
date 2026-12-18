# Sprint 040 — `topology/definition.py` and `topology/join.py` open with one plain sentence

```yaml
---
id: 040
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `2f3fb7fc`.

## scope

Replace the five-line comment banner at the top of `src/substrate/topology/definition.py` with a one-sentence module docstring, and replace the module docstring of `src/substrate/topology/join.py` (15 lines) with one plain sentence. The property to check: each file has a docstring of one line that cites no stage, sprint, section mark, round, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topology/definition.py`, lines 1–12
- `src/substrate/topology/join.py`, lines 1–20

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- No statement changes. In `definition.py`, NOTE 4 (above `class Fragment`) and NOTE 3 (above `class Topology`) stay word for word where they are; the banner removed here is not one of the Architect's NOTE comments.
- The path `substrate.topology.definition`, which substrate-ui imports, does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/definition.py`
- `src/substrate/topology/join.py`

### Steps

1. In `src/substrate/topology/definition.py`, replace lines 3–7: two rule lines made of `# ─` characters and, between them, the three comment lines that begin `# Fragment, Initial, Topology, and translation helpers — merged from`, `# declaration.py (r4:912-917).` and `# and a fresh firing policy are minted per run`. Put this one line in their place:

```python
"""Topology, Initial and Fragment: the declaration of a run, and its lowering to a Registration."""
```

   Line 8 (blank) and line 9 (`from __future__ import annotations`) stay; the docstring is then line 3 and the `__future__` import line 5.
2. In `src/substrate/topology/join.py`, replace lines 3–17 (from the line that begins `"""joins — ` and ends `(refactor stage 9, composition).` to the line holding only `"""`) with this one line:

```python
"""Join: a named fan-in that is ready when a keyed group of events reaches a count."""
```

### Content assertions

- `sed -n 3p src/substrate/topology/definition.py` prints `"""Topology, Initial and Fragment: the declaration of a run, and its lowering to a Registration."""`.
- `sh -c "! grep -q '^# ─' src/substrate/topology/definition.py"` returns 0.
- `grep -cF '"""Join: a named fan-in that is ready when a keyed group of events reaches a count."""' src/substrate/topology/join.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- `grep -c '^# NOTE:' src/substrate/topology/definition.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/definition.py src/substrate/topology/join.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/definition.py src/substrate/topology/join.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/definition.py src/substrate/topology/join.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_to_registration.py tests/library/test_joins.py tests/kernel/test_errors_name_the_value.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, both NOTE comments in `definition.py` are unchanged, and every command above returns 0.

## notes

- Inventory instances D27 and D28.
- `from __future__ import annotations` may follow a module docstring; it must only precede other statements.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

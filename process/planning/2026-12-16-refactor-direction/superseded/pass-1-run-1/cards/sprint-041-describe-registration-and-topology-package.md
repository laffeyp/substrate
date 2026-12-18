# Sprint 041 — `topology/registration.py` and `topology/__init__.py` open with one plain sentence

```yaml
---
id: 041
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history; a missing description is written). Written against substrate `2f3fb7fc`.

## scope

Replace the first six lines of the module docstring of `src/substrate/topology/registration.py` with one plain sentence, keeping the Architect's NOTE that the docstring holds, and give `src/substrate/topology/__init__.py`, which has none, a one-sentence docstring. The property to check: each docstring opens with the sentence given, and the five NOTE lines of `registration.py` are unchanged.

## prerequisites

- none (independent of sprints 010 and 031, which change other lines of the same two files)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topology/registration.py`, lines 1–18
- `src/substrate/topology/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- In `registration.py`, lines 9–16 stay exactly as they are: the blank line 9, NOTE 2 at lines 10–14 (from `NOTE: this is a design with too much indirection.` to `predicates, events, routes, ... etc)), removing all the uncessary abstraction we have here.`), the blank line 15 and the closing `"""` at line 16. No word of the NOTE is corrected.
- No statement changes in either file.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/registration.py`
- `src/substrate/topology/__init__.py`

### Steps

1. In `src/substrate/topology/registration.py`, replace lines 3–8 (from `"""The registration set (design §4.1).` through the line that ends ``a `Topology` satisfies it.``) with this one line, which opens the docstring and does not close it:

```python
"""The Registration a Topology lowers to, and the Budget and Cap a Producer declares.
```

   The docstring then reads: that sentence, a blank line, the five NOTE lines, a blank line, `"""`.
2. In `src/substrate/topology/__init__.py`, line 3 is blank and line 4 is `from .builder import TopologyBuilder`. Put the docstring on line 3 and keep one blank line under it, so lines 3–5 read:

```python
"""The topology package: Topology and what is declared, built and registered with it."""

from .builder import TopologyBuilder
```

### Content assertions

- `sed -n 3p src/substrate/topology/registration.py` prints `"""The Registration a Topology lowers to, and the Budget and Cap a Producer declares.`
- `uv run --locked --extra dev --python 3.12 python -c "import ast, re; d = ast.get_docstring(ast.parse(open('src/substrate/topology/registration.py').read())); lines = d.split('\n'); assert lines[0] == 'The Registration a Topology lowers to, and the Budget and Cap a Producer declares.' and lines[1] == '' and lines[2].startswith('NOTE: this is a design with too much indirection.') and len(lines) == 7 and lines[6].endswith('removing all the uncessary abstraction we have here.'); assert not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment', d, re.I)"` returns 0.
- `sed -n 3p src/substrate/topology/__init__.py` prints `"""The topology package: Topology and what is declared, built and registered with it."""`.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; d = ast.get_docstring(ast.parse(open('src/substrate/topology/__init__.py').read())); assert d and '\n' not in d"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/registration.py src/substrate/topology/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/registration.py src/substrate/topology/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/registration.py src/substrate/topology/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_to_registration.py tests/topology/test_builder_equivalence.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, NOTE 2 is unchanged, and every command above returns 0.

## notes

- Inventory instances D29 and D26. NOTE 2 is the one Architect comment written inside a docstring; `scripts/strip_comments.py` keeps a module docstring whole, so the comment check passes with the NOTE where it is.
- `python -c` reads the docstring through `ast.get_docstring`, which strips the common indentation and the trailing blank line; that is why the check counts seven lines (sentence, blank, five NOTE lines).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

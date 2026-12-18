# Sprint 042 — `predicate/definition.py` and `producer/definition.py` open with one plain sentence

```yaml
---
id: 042
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `2f3fb7fc` as sprints 007 and 013 leave it.

## scope

Replace the module docstring of `src/substrate/predicate/definition.py` (6 lines) and of `src/substrate/producer/definition.py` (2 lines) with one plain sentence each, saying what the file holds when pass 1 ends. The property to check: each docstring is one line and cites no stage, sprint, section mark, round, decision or amendment.

## prerequisites

- 007 and 013 (`producer/definition.py` holds the shapes and `on_failure` that its new sentence names)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/predicate/definition.py`, lines 1–27
- `src/substrate/producer/definition.py`, lines 1–8

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. NOTE 10 (four comment lines above `type Predicate[E]`) and NOTE 14 (three comment lines above `def on_failure`) stay word for word where they are.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/predicate/definition.py`
- `src/substrate/producer/definition.py`

### Steps

1. In `src/substrate/predicate/definition.py`, replace lines 3–8 (from the line that begins `"""Predicate combinators (r4:923)` to the line holding only `"""`) with this one line:

```python
"""The Predicate type alias, a callable from Ctx to bool, and the completed combinator."""
```

2. In `src/substrate/producer/definition.py`, replace lines 3–4 (from `"""Producer, Body, ContextBody — the authoring surface for a Producer declaration` to the line that ends `Split out of declaration.py in stage 12."""`) with this one line:

```python
"""Producer and the body it is declared from, the shapes the runtime drives, and on_failure."""
```

### Content assertions

- `grep -cF '"""The Predicate type alias, a callable from Ctx to bool, and the completed combinator."""' src/substrate/predicate/definition.py` prints `1`.
- `grep -cF '"""Producer and the body it is declared from, the shapes the runtime drives, and on_failure."""' src/substrate/producer/definition.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- `grep -c '^# NOTE:' src/substrate/predicate/definition.py` prints `1`; `grep -c '^# NOTE:' src/substrate/producer/definition.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate/definition.py src/substrate/producer/definition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate/definition.py src/substrate/producer/definition.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/predicate/definition.py src/substrate/producer/definition.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/kernel/test_on_failure.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, both NOTE comments are unchanged, and every command above returns 0.

## notes

- Inventory instances D11 and D12.
- The sentence for `predicate/definition.py` says what the file holds today, a type alias and one function. The Architect's comment 10 says that is not what a Predicate is; plan pass 3 makes the Predicate a rule object, and the card that does so rewrites the sentence with the code.
- Both files move when their packages are collapsed into `predicate.py` and `producer.py` (deck, remaining cards); the sentences go with them.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

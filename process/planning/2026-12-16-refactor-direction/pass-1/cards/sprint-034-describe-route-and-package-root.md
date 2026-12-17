# Sprint 034 — `route.py` and `substrate/__init__.py` open with one plain sentence

```yaml
---
id: 034
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `2f3fb7fc`.

## scope

Replace the module docstring of `src/substrate/route.py` (2 lines) and of `src/substrate/__init__.py` (12 lines) with one plain sentence each. The property to check: each docstring is one line and cites no stage, sprint, section mark, round, decision, amendment or spec draft.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/route.py`, lines 1–6
- `src/substrate/__init__.py`, lines 1–16

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change; no import and no entry of `__all__` is touched.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/route.py`
- `src/substrate/__init__.py`

### Steps

1. In `src/substrate/route.py`, replace lines 3–4 (from `"""Slot and Route — Route targets and the Route declaration (r4:911). Split out of` to `declaration.py."""`) with this one line:

```python
"""Slot and Route: where a Route stages a value, and the rule that stages it."""
```

2. In `src/substrate/__init__.py`, replace lines 3–14 (from `"""Substrate — a concurrent streaming dataflow runtime.` to the line holding only `"""`) with this one line:

```python
"""Substrate runs Producers concurrently on one ordered, append-only Bus and records the run."""
```

### Content assertions

- `grep -cF '"""Slot and Route: where a Route stages a value, and the rule that stages it."""' src/substrate/route.py` prints `1`.
- `grep -cF '"""Substrate runs Producers concurrently on one ordered, append-only Bus and records the run."""' src/substrate/__init__.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:|DRAFT|v15', d, re.I)" <path>` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/kernel/test_routes.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

Both files open with the sentence given, and every command above returns 0.

## notes

- Inventory instances D15 and D1. The old package docstring pointed readers at `docs/api.md` and named spec drafts two revisions old (kernel v15, product DRAFT 7, technical DRAFT 5; the current ones are v17, DRAFT 8, DRAFT 6). `tests/test_public_api.py` is what holds `__all__` and `docs/api.md` equal; it does not read this docstring.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

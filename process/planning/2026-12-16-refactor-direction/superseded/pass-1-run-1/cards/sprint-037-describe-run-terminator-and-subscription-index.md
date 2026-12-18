# Sprint 037 — `runtime/run_terminator.py` and `runtime/subscription_index.py` open with one plain sentence

```yaml
---
id: 037
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `2f3fb7fc`.

## scope

Replace the module docstring of `src/substrate/runtime/run_terminator.py` (12 lines) and of `src/substrate/runtime/subscription_index.py` (1 line, with a section citation) with one plain sentence each. The property to check: each docstring is one line and cites no stage, sprint, section mark, round, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/run_terminator.py`, lines 1–16
- `src/substrate/runtime/subscription_index.py`, lines 1–14

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. NOTE 8 (the two comment lines above `class SubscriptionIndex`) stays word for word where it is.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_terminator.py`
- `src/substrate/runtime/subscription_index.py`

### Steps

1. In `src/substrate/runtime/run_terminator.py`, replace lines 3–14 (from `"""How a run ends: consulting the TerminationPolicy, the stuck-quiescent guard, and the` to the line holding only `"""`) with this one line:

```python
"""How a run ends: the TerminationPolicy is consulted and the terminal frames are written."""
```

2. In `src/substrate/runtime/subscription_index.py`, replace line 3.

   Old:

```python
"""The subscription dispatch index (technical §6.5): which subscribers an event matches."""
```

   New:

```python
"""The subscription index: which subscribers an event reaches, by kind and by Producer."""
```

### Content assertions

- `grep -cF '"""How a run ends: the TerminationPolicy is consulted and the terminal frames are written."""' src/substrate/runtime/run_terminator.py` prints `1`.
- `grep -cF '"""The subscription index: which subscribers an event reaches, by kind and by Producer."""' src/substrate/runtime/subscription_index.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- `grep -c '^# NOTE: Here again is the idea of a subscription' src/substrate/runtime/subscription_index.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/run_terminator.py src/substrate/runtime/subscription_index.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/run_terminator.py src/substrate/runtime/subscription_index.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/run_terminator.py src/substrate/runtime/subscription_index.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_subscription_index.py tests/kernel/test_run_finalised_is_terminal.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, NOTE 8 is unchanged, and every command above returns 0.

## notes

- Inventory instances D20 and D21.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

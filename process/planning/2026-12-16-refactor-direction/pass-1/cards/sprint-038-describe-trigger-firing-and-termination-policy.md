# Sprint 038 — `runtime/trigger_firing.py` and `termination/policy.py` open with one plain sentence

```yaml
---
id: 038
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `2f3fb7fc`.

## scope

Replace the module docstring of `src/substrate/runtime/trigger_firing.py` (1 line, with section citations) and of `src/substrate/termination/policy.py` (8 lines) with one plain sentence each. The property to check: each docstring is one line and cites no stage, sprint, section mark, round, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/trigger_firing.py`, lines 1–36
- `src/substrate/termination/policy.py`, lines 1–12

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. NOTE 5 (the nine comment lines above `class Firing`) stays word for word where it is.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/trigger_firing.py`
- `src/substrate/termination/policy.py`

### Steps

1. In `src/substrate/runtime/trigger_firing.py`, replace line 3.

   Old:

```python
"""Firing: append-cycle step 5, evaluating Predicates and firing Triggers (technical §6.2, §10)."""
```

   New:

```python
"""Firing: evaluates the Predicate of each matching Trigger and schedules its Producer."""
```

2. In `src/substrate/termination/policy.py`, replace lines 3–10 (from `"""TerminationPolicy + the standard recipe set (kernel §8; F-TERM-1, F-LIFE-2).` to the line holding only `"""`) with this one line:

```python
"""TerminationPolicy, the Decision it returns, the context it reads, and the quiescence policy."""
```

### Content assertions

- `grep -cF '"""Firing: evaluates the Predicate of each matching Trigger and schedules its Producer."""' src/substrate/runtime/trigger_firing.py` prints `1`.
- `grep -cF '"""TerminationPolicy, the Decision it returns, the context it reads, and the quiescence policy."""' src/substrate/termination/policy.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- `grep -c '^# NOTE: I think this is another example of the confusion of core concepts' src/substrate/runtime/trigger_firing.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/trigger_firing.py src/substrate/termination/policy.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/trigger_firing.py src/substrate/termination/policy.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/trigger_firing.py src/substrate/termination/policy.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_robustness_storage_and_cooldown.py tests/kernel/test_cancel_others.py tests/command_line/test_command_line.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, NOTE 5 is unchanged, and every command above returns 0.

## notes

- Inventory instances D22 and D24. `termination/policy.py` keeps its path; substrate-ui imports `substrate.termination.recipes`, which imports it.
- Each sentence says what the file does when pass 1 ends. `Firing` sits in `runtime/` today; the Architect's comment 5 says firing is the Trigger's, and plan pass 3 moves it there. The card that moves it rewrites this sentence with the code.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

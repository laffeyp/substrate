# Sprint 657 — `research/swebench/solver/repair.py` and `select_regression.py` open with one plain sentence

```yaml
---
id: 657
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 563 leaves `research/swebench/solver/repair.py`: 563 changes line 28, an import, and keeps the file's length; lines 3–17 are unchanged. No written card before this one changes `select_regression.py`.

## scope

Replace the module docstrings of `research/swebench/solver/repair.py` (lines 3–17, which cite "review #59") and `research/swebench/solver/select_regression.py` (lines 3–33, which cite "review #65" and "review #69") with one plain sentence each, saying what the file does. The property to check: each file's module docstring is the one line below, and the tests that import the two files pass.

## prerequisites

- 563

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/solver/repair.py` (123 lines)
- `research/swebench/solver/select_regression.py` (134 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no code changes. The repair prompt text in `build_repair_prompt` stays.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/repair.py`
- `research/swebench/solver/select_regression.py`

### Steps

1. In `research/swebench/solver/repair.py`, replace lines 3–17.

   Old:

```python
"""REPAIR — the swebench solver's repair phase.

Nests the shared best-of-N + correction loop (`agents/patterns/best_of_n`) with two
swebench-specific factories:

  - the DRAFTER (the ONLY model work): emits SEARCH/REPLACE edits for the issue + its edit
    locations, and on a correction round the prior candidate's apply failures.
  - the VALIDATOR (deterministic): the applier. For each candidate it clones the repo at base_commit
    into a PRISTINE local clone (the applier's precondition, review #59), applies the edits, and
    emits Verdict (applied cleanly?) + AppliedPatch (the git-diff `model_patch`).

The loop's Solved is an internal hand-off: SELECT (a later phase) reranks ALL of the round's
AppliedPatches, so the swebench topology passes its own termination (Solved is not the run terminal
here).
"""
```

   New:

```python
"""The repair phase: a model drafts SEARCH/REPLACE edits and the applier validates each one."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 109 lines.

2. In `research/swebench/solver/select_regression.py`, replace lines 3–33.

   Old:

```python
"""SELECT regression-set choice — the firewall-clean, deterministic test picker (finding 17b, review
#65).

The problem (review #65): at base_commit the repo's existing tests encode the OLD (buggy) behavior,
and the fixed-behavior tests (FAIL_TO_PASS) are absent. So "run every existing test" PENALIZES a
correct patch that intentionally changes buggy-but-tested behavior — those tests fail though the
patch is right. A naive "passed-before -> must-pass-after" baseline has the same flaw. The fix
(Agentless's step) is to use as the regression set only the tests UNRELATED to the issue.

This v1 is a DETERMINISTIC proximity heuristic, not a model call (review #65: the regression set is
a SELECTOR input, not the grade — a mis-pick lowers selection quality but can't poison the oracle
verdict, so don't over-engineer; make a model picker a MEASURED upgrade later, same recall@k
discipline). A test file is "related to the change" — and therefore EXCLUDED from the regression set
— if any of:
  - the candidate patch touches it directly (it's a test the fix edits),
  - it shares a directory with a file the patch touches,
  - its name stem matches a touched source file's stem (test_blueprints.py ~
    src/flask/blueprints.py) — the common test<->module pairing, the signal directory alone misses
    when tests live in a separate tree.

THE FIREWALL (precise — review #69): this is firewall-clean on test SELECTION-BY-CONTENT and on the
solver's localize/repair — the candidate `model_patch` and the repo `test_files` come from the
CHECKOUT, never the PASS_TO_PASS field, and the eval_script's test selection is never reused. It is
HARNESS-ASSISTED on the regression FILE-SET: `exclude` is the held-out `test_patch` file PATHS
(grade metadata — path-only, never reaching the solver, so not a teach-to-the-test leak), used to
drop issue-related test files that PROXIMITY MISSES (non-co-located). That modestly spares a correct
patch from a test a self-contained solver couldn't know to skip. `exclude_delta` measures exactly
how often that assist bites per instance, so the advantage is disclosed, not silent (don't report a
flat "firewall-clean" rate). A separate runtime filter (passed-at-base) is applied where the tests
actually run; this module only chooses WHICH test files are eligible.
"""
```

   New:

```python
"""Picks the regression test files unrelated to a patch, and builds their test command."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 104 lines.

### Content assertions

- `sed -n 3p research/swebench/solver/repair.py` prints `"""The repair phase: a model drafts SEARCH/REPLACE edits and the applier validates each one."""`.
- `sed -n 3p research/swebench/solver/select_regression.py` prints `"""Picks the regression test files unrelated to a patch, and builds their test command."""`.
- `test "$(wc -l < research/swebench/solver/repair.py | tr -d ' ')" = 109 && test "$(wc -l < research/swebench/solver/select_regression.py | tr -d ' ')" = 104` returns 0.
- `sh -c "! grep -q 'review #' research/swebench/solver/repair.py research/swebench/solver/select_regression.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/repair.py research/swebench/solver/select_regression.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/repair.py research/swebench/solver/select_regression.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_swebench_repair.py research/tests/swebench/solver/test_swebench_select_regression.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as after card 563; the two files import `repair` and `select_regression`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-56 and G4-57; Settled G3. Old paragraphs go (chunk 1 Settled 9). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 373 — one-sentence docstrings for `swebench/solver/applier.py` and `swebench/solver/repair.py`

```yaml
---
id: 373
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/swebench/solver/applier.py` and `research/swebench/solver/repair.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/solver/applier.py`
- `research/swebench/solver/repair.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/applier.py`
- `research/swebench/solver/repair.py`

### Change 1: `research/swebench/solver/applier.py`, lines 3–33

Old:

```python
"""The SEARCH/REPLACE applier — REPAIR's deterministic core (design §4b, KIT_DIARY finding 11).

The one component where a v1 shortcut poisons the MEASUREMENT, not just lowers it: a candidate that
fails to apply for MECHANICAL reasons (ambiguous match, whitespace drift, overlap) confounds "the
model wrote a bad fix" with "the applier dropped a good one". So the contract is pinned and
deterministic:

  - SEARCH/REPLACE blocks (Aider/Agentless format), NOT unified diffs (LLMs miscount `@@` lines).
  - Unique-match-or-reject via a TIERED match: (1) exact-byte; (2) if zero, a
    leading-whitespace-flexible line match, accepted ONLY if still UNIQUE; NEVER fuzzy/similarity.
    Zero/multi at every tier -> reject.
  - File creation: an empty SEARCH block writes a whole new file (path must not already exist).
  - Overlap: all blocks resolve against the ORIGINAL file, spliced in one pass; overlapping spans ->
    reject.
  - CRLF: the file's real line endings are detected and restored on write.
  - Atomic, all-or-nothing across the whole candidate: every file's every block resolves, or nothing
    is written.
  - Output is `git diff` on the clone, NEVER hand-built hunks -> the `model_patch`.

Deterministic given (candidate text, repo state): its observation contract (#24) is an ordinary unit
test.

Block format (markers each on their own line):

    # path: pkg/mod.py
    <<<<<<< SEARCH
    <exact source to find>
    =======
    <replacement>
    >>>>>>> REPLACE
"""
```

New:

```python
"""Applies SEARCH/REPLACE edit blocks to a git checkout, all or nothing, and returns the diff."""
```

### Change 2: `research/swebench/solver/repair.py`, lines 3–17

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

### Content assertions

- `grep -Fxq '"""Applies SEARCH/REPLACE edit blocks to a git checkout, all or nothing, and returns the diff."""' research/swebench/solver/applier.py`
- `grep -Fxq '"""The repair phase: a model drafts SEARCH/REPLACE edits and the applier validates each one."""' research/swebench/solver/repair.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/applier.py research/swebench/solver/repair.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/applier.py research/swebench/solver/repair.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/solver/applier.py research/swebench/solver/repair.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_swebench_applier.py research/tests/swebench/solver/test_swebench_repair.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old texts cite a section mark, a diary finding, a review and `agents/patterns/best_of_n`, a path that does not exist. The edit-block format stays written in `build_repair_prompt` (`repair.py`) and in the marker constants (`applier.py`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.

---
id: 456
status: pending
phase: 5
pass_kind: docs
---

# Sprint 456 — a build and a review say what they are

*Committed in substrate-ui.*

## scope

The docstrings of `build_and_review_runs/build.py` and `review.py` say what each module does and tell no history.

## prerequisites

- 453 (changes the two files)

## context_files

- `../standards/python-form.md`, rule 8
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/build_and_review_runs/build.py`
- `topologies/session/build_and_review_runs/review.py`

## signal contract

### Emits

- none; docstrings

### Consumes

- the files under `context_files`

### Invariants

- No line of code changes.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/build_and_review_runs/build.py`
- `topologies/session/build_and_review_runs/review.py`

### Edits

**`topologies/session/build_and_review_runs/build.py`**. Old:

```python
"""Build: one task worked in its own worktree (research r9 § 2, § 8.1).

The input is a sprint card through the `build` tool. Only the task is required; the card's other
fields (the files it touches, the files to read first, notes, or a whole card) are optional, and
the tool's description tells the calling model what good input looks like. Like a stone channel
that directs water: a full card fills every channel, a bare task runs through the main one, and the
build works either way. The tool fills in the repository, the model and the branch.

The worker is a run session (K329) on a new branch `build/<run_id>`, in a worktree of the
repository's HEAD. The worktree is its only context: it gets the role prompt and guidance a session
of its model class gets, and no memory index or parent context. Its first message is the card. It
works to the end of its turn, and its report and branch come back to the caller (K330). The build
never merges.
"""
```

New:

```python
"""A build: one task worked by a session of its own, in its own worktree.

The input is a card through the `build` tool. Only the task is required; the files it touches, the
files to read first, notes, or a whole card are optional. The tool fills in the repository, the
model and the branch.

The worker is a run session on a new branch `build/<run_id>`, in a worktree of the repository's
HEAD. The worktree is its only context: it gets the role prompt and guidance a session of its model
class gets, and no memory index or parent context. Its first message is the card. It works to the
end of its turn, and its report and branch come back to the caller. The build never merges.
"""
```

**`topologies/session/build_and_review_runs/review.py`**. Old:

```python
"""Review: a one-shot run that reviews a target in a style (research r9 § 8.3).
```

New:

```python
"""A review: a target read in a style by a session of its own.
```

Old:

```python
the review. The runs are held by the caller (K330): they return at once, and each review comes
back to the caller's model when it ends.
"""
```

New:

```python
the review. The caller holds the runs: they return at once, and each review comes back to the
caller's model when it ends.
"""
```

### Content assertions

- `sh -c '! grep -nE "§|research r[0-9]|\(K[0-9]+\)" topologies/session/build_and_review_runs/build.py topologies/session/build_and_review_runs/review.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/build_and_review_runs` returns 0
- `uv run --project . ruff format --check topologies/session/build_and_review_runs` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400 topologies/session/build_and_review_runs/build.py topologies/session/build_and_review_runs/review.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; no code changes.

## rules

- 8: the first line is one sentence, and no sprint, section or decision is named.

## done criteria

Both docstrings can be understood without the documents they cited.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

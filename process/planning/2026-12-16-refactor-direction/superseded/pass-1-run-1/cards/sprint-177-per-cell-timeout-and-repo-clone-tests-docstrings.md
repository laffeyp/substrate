# Sprint 177 — the per-cell timeout and repo-clone tests open with one plain sentence

```yaml
---
id: 177
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file.

## scope

Replace the module docstrings of `research/tests/swebench/test_per_cell_timeout.py` (which cites sprint 198 and names `assay/swebench_timeouts.json` and `assay/swebench.py`, paths that do not exist) and `research/tests/swebench/test_repo_clone_events.py` (which cites sprint 190 and a § mark) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their six tests.

## prerequisites

- none (deck order: after 176)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/test_per_cell_timeout.py` (57 lines)
- `research/tests/swebench/test_repo_clone_events.py` (94 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; the assertion messages on lines 50 and 54 of `test_per_cell_timeout.py` ("Sprint 198 …", "Sprint 199b …") are strings in a test body and stay. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_per_cell_timeout.py`
- `research/tests/swebench/test_repo_clone_events.py`

### Steps

1. In `research/tests/swebench/test_per_cell_timeout.py`, replace lines 3–14.

   Old:

```python
"""Sprint 198 (roadmap v2 S8): the confirmatory runner's per-cell wall-clock derives from
the per-repo timeout table (`assay/swebench_timeouts.json`), capped by `RUN_TIMEOUT`.

`timeout_for_instance(instance_id)` at `assay/swebench.py:107` reads the table and returns
the wall-clock deadline for one instance. Sprint 198 uses it at the runner's
`asyncio.wait_for` boundary. Pin the semantics:

- A repo present in the table gets its declared timeout.
- A repo absent from the table falls back to the default (`_DEFAULT_TIMEOUT_SECONDS`, 60 min).
- The runner caps at `RUN_TIMEOUT` — an operator setting `SWEBENCH_RUN_TIMEOUT=600` gets 600 max
  even for sympy.
"""
```

   New:

```python
"""Tests the per-repository timeout table and its use in the confirmatory runner."""
```

   The file is then 46 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/tests/swebench/test_repo_clone_events.py`, replace lines 3–16.

   Old:

```python
"""Sprint 190 (roadmap v2 S5.5): `_mother_clone` emits typed events on stderr.

The B5 GitHub-clone boundary runs in the prep phase before any substrate topology starts.
Sprint 190 emits typed `RepoCloneRequested` / `RepoCloneCached` / `RepoCloned` /
`RepoCloneFailed` events to stderr as canonical JSON lines. Pins:
- Cache hit path emits `RepoCloneRequested` then `RepoCloneCached`.
- Cache miss + successful fetch emits `RepoCloneRequested` then `RepoCloned` with a
  `fetch_ms` field.
- Kind names match vocab v0.3 § G.4.
- Every event is one canonical JSON line on stderr with `boundary=repo_clone`.

Cache-miss test skipped (would require a live github fetch); cache-hit test uses a
pre-populated fake mother directory to exercise the fast path deterministically.
"""
```

   New:

```python
"""Tests the events the repository clone cache writes to stderr."""
```

   The file is then 81 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/swebench/test_per_cell_timeout.py` prints `"""Tests the per-repository timeout table and its use in the confirmatory runner."""`.
- `sed -n 3p research/tests/swebench/test_repo_clone_events.py` prints `"""Tests the events the repository clone cache writes to stderr."""`.
- `test "$(wc -l < research/tests/swebench/test_per_cell_timeout.py)" -eq 46 && test "$(wc -l < research/tests/swebench/test_repo_clone_events.py)" -eq 81` returns 0.
- `sh -c "! grep -qE 'assay/swebench' research/tests/swebench/test_per_cell_timeout.py"` returns 0.
- `sh -c "! grep -qiE 'sprint|§' research/tests/swebench/test_repo_clone_events.py"` returns 0.
- `head -1 research/tests/swebench/test_per_cell_timeout.py research/tests/swebench/test_repo_clone_events.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_per_cell_timeout.py research/tests/swebench/test_repo_clone_events.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_per_cell_timeout.py research/tests/swebench/test_repo_clone_events.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_per_cell_timeout.py research/tests/swebench/test_repo_clone_events.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `6 passed` (4 and 2), as at `76feb96b`. The clone-failure test replaces `subprocess.run` for `git clone`; no network is used.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 47 and 48 of the list in `DECK-chunk-1.md` (deck Settled 9).
- The table the tests read is `research.swebench.harness._SWEBENCH_TIMEOUTS_PATH`; the sentence names no path.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

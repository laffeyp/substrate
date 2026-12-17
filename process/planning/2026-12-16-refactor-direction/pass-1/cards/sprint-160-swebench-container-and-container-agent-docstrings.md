# Sprint 160 — the SWE-bench container workspace and container agent open with one plain sentence

```yaml
---
id: 160
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/swebench/container.py` or `research/swebench/container_agent.py`.

## scope

Replace the module docstrings of `research/swebench/container.py` (eighteen lines, citing reviews "#69/#71") and `research/swebench/container_agent.py` (fourteen lines) with one plain sentence each, saying what the file does. The search of the review lists both for a path that does not exist, `tests/bash`, a fragment of the prose "run tests/bash"; the two docstrings carry no citation in the search's pattern, and they are replaced because a module docstring is one plain sentence (deck Settled 9). The property to check: each file's module docstring is one line, equal to the sentence below, and the tests that import the two modules pass.

## prerequisites

- none
- Deck order: after 159.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/container.py` (127 lines)
- `research/swebench/container_agent.py` (140 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no line of code or `__all__` changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/container.py`
- `research/swebench/container_agent.py`

### Steps

1. In `research/swebench/container.py`, replace lines 3–21.

   Old:

```python
"""Container backend — a LIVE instance container an executing topology edits and runs tests in.

The faithful workspace: bring up the instance's eval image (repo at `/testbed`, deps installed),
keep it alive, and route a topology's read/edit/bash actions into it via `docker exec`. The patch is
`git diff` in-container — the same seam as the host backend, just produced inside the container. For
agents that run tests/bash while solving (where the host backend's static clone can't help them).

CONTAMINATION LOCKDOWN (reviews #69/#71): inside the eval image an agent with bash could reach the
network (`pip install` the fixed package version) or LOCAL git history (the fixing commit is a
descendant of base_commit, reachable via `git log --all` / `git show <sha>`). Guards, all at
`start()`:
  - `--network none` — no fetch, no pip-from-index.
  - strip all git remotes — no `git fetch`.
  - NEUTER LOCAL HISTORY — detach HEAD at base, delete every branch/tag ref, expire the reflog, so
    no ref reaches the fix; `git log --all` then shows only base + its ancestors (#71 NET 2).
Residual (documented, not silent): the fix's loose objects still exist until gc, so an agent that
already KNEW the exact fix SHA could `git show` it — but it has no way to learn the SHA once no ref
points to it.
"""
```

   New:

```python
"""A locked-down live SWE-bench instance container that a topology reads, edits and tests in."""
```

   The file is then 109 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/swebench/container_agent.py`, replace lines 3–16.

   Old:

```python
"""Container-backend coding AGENT — a read/edit/bash loop that solves inside the live instance
container.

The executing arm: unlike the host backend's single blind file pick, the agent can read several
files, edit, and run tests/bash to check its work, iterating up to a step budget — all inside the
locked-down container (`ContainerWorkspace`). The patch is `git diff` in-container at the end. Any
model drops in via `Responder`.

Action protocol (one action per step, parsed from the model's reply):
    ACTION: read_file   PATH: <path>
    ACTION: edit_file   PATH: <path>  + a SEARCH/REPLACE block
    ACTION: bash        CMD: <shell>
    ACTION: done
"""
```

   New:

```python
"""A read, edit and bash agent loop that solves a SWE-bench instance inside its live container."""
```

   The file is then 127 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/swebench/container.py` prints `"""A locked-down live SWE-bench instance container that a topology reads, edits and tests in."""`.
- `sed -n 3p research/swebench/container_agent.py` prints `"""A read, edit and bash agent loop that solves a SWE-bench instance inside its live container."""`.
- `test "$(wc -l < research/swebench/container.py)" -eq 109 && test "$(wc -l < research/swebench/container_agent.py)" -eq 127` returns 0.
- `sh -c "! grep -qE '#69|#71|tests/bash' research/swebench/container.py research/swebench/container_agent.py"` returns 0.
- `head -1 research/swebench/container.py research/swebench/container_agent.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/container.py research/swebench/container_agent.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/container.py research/swebench/container_agent.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_container_workspace_quoting.py research/tests/swebench/test_assay_swebench_agent.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `8 passed`, as at `76feb96b`. `test_container_workspace_quoting.py` imports `research.swebench.container`; `test_assay_swebench_agent.py` imports `research.swebench.container_agent`. Neither starts Docker.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 13 and 14 of the list in `DECK-chunk-1.md`. The sentence says what the file does when pass 1 ends (deck Settled 9). The three lockdown guards the old text listed stay in `ContainerWorkspace.start` (lines 57–82 before the card): `--network none`, the remote removal, and the ref deletion and reflog expiry. The action protocol stays in `_prompt` and the `_ACTION`, `_PATH`, `_CMD` and `_SR` patterns.
- `W505` holds docstrings to 100 columns; the new lines are 96 and 98 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

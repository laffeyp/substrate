# Sprint 381 — one-sentence docstrings for `swebench/container.py` and `swebench/container_agent.py`

```yaml
---
id: 381
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/swebench/container.py` and `research/swebench/container_agent.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/container.py`
- `research/swebench/container_agent.py`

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

- `research/swebench/container.py`
- `research/swebench/container_agent.py`

### Change 1: `research/swebench/container.py`, lines 3–21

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

### Change 2: `research/swebench/container_agent.py`, lines 3–16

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

### Content assertions

- `grep -Fxq '"""A locked-down live SWE-bench instance container that a topology reads, edits and tests in."""' research/swebench/container.py`
- `grep -Fxq '"""A read, edit and bash agent loop that solves a SWE-bench instance inside its live container."""' research/swebench/container_agent.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/container.py research/swebench/container_agent.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/container.py research/swebench/container_agent.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/container.py research/swebench/container_agent.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_container_workspace_quoting.py research/tests/swebench/test_assay_swebench_agent.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old text of `container.py` cites two reviews. The action protocol stays written in `_prompt` (`container_agent.py`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.

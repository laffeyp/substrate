# Sprint 530 — core refactor baseline and isolated worktree

```yaml
---
id: 530
status: pending
phase: core-architecture-refactor (E0 baseline)
pass_kind: observation
---
```

## scope

Record current `substrate` HEAD, core source hashes, and pytest/import-linter baselines for `tests/kernel`, `tests/record`, and `tests/topology`. Create branch `core-architecture-refactor-r3` and worktree `worktrees/core-architecture-refactor-r3/substrate` at that HEAD without modifying `src/` on either checkout. Evidence only; no production writes.

## prerequisites

- none

## context_files

- `../sdd-kit-k2-beta/AGENTS.md`
- `process/WORKING_AGREEMENT.md`
- `process/BLACKBOARD.md` (decision entries; tail from 2026-12-14 through 2026-12-15)
- `process/planning/2026-12-14-core-architecture-refactor/README.md`
- `process/planning/2026-12-14-core-architecture-refactor/BREAKDOWN-2026-12-15-core-refactor-execution.md`
- `process/planning/2026-12-14-core-architecture-refactor/implementation-r3/baseline/CR-001/` (prior evidence layout)

## signal contract

### Emits

No runtime lifecycle tags. This sprint is observation-only; the Signal Report `signal_trace` narrates command outcomes only.

### Invariants

- `substrate/` on `main` has no staged or unstaged changes under `src/` after the sprint.
- Baseline artifacts live under `process/planning/2026-12-14-core-architecture-refactor/implementation-r3/baseline/CR-530/` (new directory).

## artifact contract

### Files created

- `process/planning/2026-12-14-core-architecture-refactor/implementation-r3/baseline/CR-530/HEAD.txt`
- `process/planning/2026-12-14-core-architecture-refactor/implementation-r3/baseline/CR-530/core-source-sha256.txt`
- `process/planning/2026-12-14-core-architecture-refactor/implementation-r3/baseline/CR-530/core-test-sha256.txt`
- `process/planning/2026-12-14-core-architecture-refactor/implementation-r3/baseline/CR-530/import-baseline.txt`
- `process/planning/2026-12-14-core-architecture-refactor/implementation-r3/baseline/CR-530/pytest-baseline.txt`
- `process/planning/2026-12-14-core-architecture-refactor/implementation-r3/baseline/CR-530/REPORT.md`

### Content assertions

- `HEAD.txt` contains `substrate_head` with the 40-character git hash at record time.
- `pytest-baseline.txt` includes `passed` summary line from the core test run.
- `import-baseline.txt` records lint-imports exit code 0.
- `REPORT.md` states worktree path and branch name.

### Command exit codes

From repo root `Agent Orchestration/`, with worktree commands targeting `substrate/`:

- `cd substrate && git status --short src/` is empty on `main` before and after.
- `cd substrate && uv sync --locked --extra dev` returns 0.
- `cd substrate && uv run --locked --extra dev lint-imports` returns 0.
- `cd substrate && uv run --locked --extra dev pytest -q tests/kernel tests/record tests/topology` returns 0.
- Worktree exists at `worktrees/core-architecture-refactor-r3/substrate` on branch `core-architecture-refactor-r3` at the same `substrate_head`.

## observation contract

After the worktree is created, repeat `git status --short src/` inside the worktree (expect empty). Paste the last five lines of `pytest-baseline.txt` into the Signal Report.

## notes

Supersedes CR-001 baseline evidence for dispatch purposes; CR-001 artifacts remain historical. If the worktree path already exists from a prior attempt, remove it per BLACKBOARD 2026-12-14 CR-010 discard before recreating.
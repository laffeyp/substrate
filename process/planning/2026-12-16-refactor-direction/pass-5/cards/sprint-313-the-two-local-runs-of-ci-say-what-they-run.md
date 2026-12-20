---
id: 313
status: pending
phase: 5
pass_kind: docs
---

# Sprint 313 — the two local runs of CI say what they run

## scope

`scripts/ci_local.sh` and `scripts/ci_local_ubuntu.sh` open with their usage and how their run differs from the hosted one, and hold no other comment and no history.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/ci_local.sh`
- `scripts/ci_local_ubuntu.sh`
- `.github/workflows/ci.yml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The versions, the gates, their order, the summary and the exit code of both scripts stay. One printed heading loses the number of a sprint.

## artifact contract

### Files created

- none

### Files modified

- `scripts/ci_local.sh`
- `scripts/ci_local_ubuntu.sh`

### Edits

**`scripts/ci_local.sh`**, lines 4–19. New:

```bash
# Runs the checks of .github/workflows/ci.yml on this machine, once for each Python version.
#
# Usage: scripts/ci_local.sh [3.12 3.13 3.14]   (default: all three)
#
# It is the project's gate: the gates are green when it exits 0. For each version it runs the linter,
# the format check, the type checker, the tests, the import contracts and the conformance suite, in an
# environment of its own, so that a dependency nobody declared fails here as it does there. Then it
# checks that no file under _deprecated/ was deleted. Unlike the hosted run, it covers this machine's
# system alone (scripts/ci_local_ubuntu.sh covers Linux), and it runs the tests with a live model when
# Ollama answers.
```

Old:

```bash
  # Sprint 175 (F13): the _deprecated/-preservation guard is a bash script, not a
  # `uv run` gate — invoke it once outside the version loop below.
  for gate in
```

New:

```bash
  for gate in
```

Old:

```bash
echo "=== _deprecated/ preservation guard (Sprint 175, hard rule 12) ==="
```

New:

```bash
echo "=== _deprecated/ preservation guard ==="
```

**`scripts/ci_local_ubuntu.sh`**, lines 4–14. New:

```bash
# Runs the Ubuntu half of .github/workflows/ci.yml on this machine, in Docker.
#
# Usage: scripts/ci_local_ubuntu.sh [3.12 3.13 3.14]   (default: 3.12)
#
# The repository is mounted read-only and copied into the container, so nothing in the working tree is
# written. On Apple silicon the container runs linux/arm64, where the hosted run has x86_64;
# DOCKER_PLATFORM=linux/amd64 runs that one, emulated and slowly. The tests with a live model are
# skipped, as they are there. The image is the full one, because the slim one has no git, which the
# tests of the workspaces need.
```

Old:

```bash
  # the NON-slim image: it carries git, which the swebench workspace/solver tests need (hosted
  # ubuntu runners preinstall it; the slim image's absence failed 29 tests — a real env diff).
  img=
```

New:

```bash
  img=
```

### Content assertions

- `sh -c '! grep -nEi "sprint|finding-|ruling|2026-" scripts/ci_local.sh scripts/ci_local_ubuntu.sh'`
- No line but a comment and the one heading changes:

```
sh -c 'test "$(git diff -U0 -- scripts/ci_local.sh scripts/ci_local_ubuntu.sh | grep -E "^[-+]" | grep -vE "^(---|\+\+\+)" | grep -vcE "^[-+] *#")" -eq 2'
```

### Command exit codes

- `bash -n scripts/ci_local.sh` returns 0
- `bash -n scripts/ci_local_ubuntu.sh` returns 0

## observation contract

None; the card changes no command. The whole scripts run for minutes, so the close of the pass is where they are run.

## rules

- 8: the description of a script is its usage, without history.

## done criteria

Each script says what it runs, and where its run and the hosted one differ.

## notes

`bash -n` reads a script and runs nothing.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

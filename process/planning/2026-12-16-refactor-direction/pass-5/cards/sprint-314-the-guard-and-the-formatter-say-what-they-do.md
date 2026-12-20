---
id: 314
status: pending
phase: 5
pass_kind: docs
---

# Sprint 314 — the guard and the formatter say what they do

## scope

`scripts/check_deprecated_preserved.sh` and `scripts/format_staged.sh` open with what they do and how they are run, without history, and hold no other comment.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/check_deprecated_preserved.sh`
- `scripts/format_staged.sh`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No command of either script changes, and no text it prints. Both repositories' hooks run the second by this path.

## artifact contract

### Files created

- none

### Files modified

- `scripts/check_deprecated_preserved.sh`
- `scripts/format_staged.sh`

### Edits

**`scripts/check_deprecated_preserved.sh`**, lines 4–25. New:

```bash
# Checks that no commit deleted a file under a _deprecated/ folder.
#
# Usage: scripts/check_deprecated_preserved.sh
#
# It names each such file that SUBSTRATE_DEPRECATED_GUARD_BASE (default origin/main) holds and HEAD
# does not, and exits 1 when it names any. Those folders keep what was retired, because reviews and
# postmortems cite it. When the base is not in this clone it says so and exits 0. With
# SUBSTRATE_ALLOW_DEPRECATED_DELETION=1 it checks nothing, for the one commit in which the Architect
# has ruled that a file may go. Run by scripts/ci_local.sh and CI.
```

Old:

```bash
# `git diff --diff-filter=D` reports files DELETED between the range's endpoints.
# Silent when the range is unresolvable (e.g., a shallow clone with no origin/main) — the
# guard fails-closed only on positive detection, not on missing history.
if ! git rev-parse
```

New:

```bash
if ! git rev-parse
```

**`scripts/format_staged.sh`**. Old:

```bash
# Format the files staged in the current repository and stage the result. strip_comments.py removes
```

New:

```bash
# Formats the files staged in the current repository and stages the result. strip_comments.py removes
```

Old:

```bash
# Fill `files` with the wholly staged files that match the patterns given.
staged() {
```

New:

```bash
find_wholly_staged() {
```

The three calls take the name. Old:

```bash
staged '*.py'
```

New:

```bash
find_wholly_staged '*.py'
```

Old:

```bash
staged '*.js' '*.cjs' '*.mjs' '*.css'
```

New:

```bash
find_wholly_staged '*.js' '*.cjs' '*.mjs' '*.css'
```

Old:

```bash
staged '*.ts' '*.tsx'
```

New:

```bash
find_wholly_staged '*.ts' '*.tsx'
```

### Content assertions

- `sh -c '! grep -nEi "sprint|F13|Twenty seconds" scripts/check_deprecated_preserved.sh'`
- `sh -c 'for f in scripts/check_deprecated_preserved.sh scripts/format_staged.sh; do ! sed -n "/^set /,\$p" "$f" | grep -E "^ *#" || exit 1; done'`
- `sh -c 'test "$(grep -c "find_wholly_staged" scripts/format_staged.sh)" -eq 4'`

### Command exit codes

- `bash scripts/check_deprecated_preserved.sh` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_format_staged.py` returns 0

## observation contract

None; the card changes no behavior. The tests run the formatter in a repository of their own.

## rules

- 8: the description of a script is its usage, without history.
- 17: the function's name says what its comment said.

## done criteria

Neither script holds a comment below its description.

## notes

`files`, the list that `find_wholly_staged` fills, is how a bash function gives back a list of names with spaces in them.

The text the guard prints still names the rule of `AGENTS.md`, because it tells the person what to do.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

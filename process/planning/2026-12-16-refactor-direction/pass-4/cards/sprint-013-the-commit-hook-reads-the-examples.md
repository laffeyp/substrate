---
id: 013
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 013 — the commit hook's own checks read `examples/`

## scope

Three checks of `.githooks/pre-commit` name the folders they read. mypy now reads what `pyproject.toml` names, and the checks for a bare `BLE001` and for a status compared with a string read `examples/` as well.

## prerequisites

- 006 (creates `examples/`)
- 012 (names `examples` in mypy's `files`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `.githooks/pre-commit`
- `scripts/check_status_literals.sh`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No check of the hook goes, and none reads less than it did.

## artifact contract

### Files created

- none

### Files modified

- `.githooks/pre-commit`

### Edits

Line numbers are those of the file at `9e291616`.

**`.githooks/pre-commit`**, line 26. Old:

```bash
if grep -rn 'noqa: BLE001[[:space:]]*$' src/ tests/ 2>/dev/null; then
```

New:

```bash
if grep -rn 'noqa: BLE001[[:space:]]*$' src/ examples/ tests/ 2>/dev/null; then
```

**`.githooks/pre-commit`**, lines 31–43. Old:

```bash
# REVIEW-2026-08-28 Q1 gate: mypy strict on `src/substrate`. The BLACKBOARD
# claimed "mypy strict clean" 111 times across 2026-06 through 2026-08; at
# review open, mypy strict was returning 10 errors across 6 files. The
# check runs in about 4 seconds when the cache is warm. Adding it to the
# pre-commit gate closes the "green is not proven" class named in memory
# `be-your-own-skeptic-green-is-not-proven`. `scripts/ci_local.sh` runs
# the full stack (pytest + lint-imports + conformance); this gate keeps
# mypy at every commit.
echo "pre-commit: mypy --strict src/substrate"
UV="$(command -v uv || echo .venv/bin/uv)"
MYPY_LOG="$(mktemp -t substrate-mypy.XXXXXX)"  # its own temp file, not a shared /tmp path (F293)
trap 'rm -f "$MYPY_LOG"' EXIT
if ! "$UV" run mypy --strict src/substrate > "$MYPY_LOG" 2>&1; then
```

New:

```bash
echo "pre-commit: mypy"
UV="$(command -v uv || echo .venv/bin/uv)"
MYPY_LOG="$(mktemp -t substrate-mypy.XXXXXX)"  # its own temp file, not a shared /tmp path (F293)
trap 'rm -f "$MYPY_LOG"' EXIT
if ! "$UV" run mypy > "$MYPY_LOG" 2>&1; then
```

**`.githooks/pre-commit`**, line 69. Old:

```bash
bash scripts/check_status_literals.sh src/ scripts/ $UI_SRC || fail=1
```

New:

```bash
bash scripts/check_status_literals.sh src/ examples/ scripts/ $UI_SRC || fail=1
```

### Content assertions

- `sh -c 'test "$(grep -c "examples/" .githooks/pre-commit)" -eq 2'`
- `sh -c '! grep -n "mypy --strict" .githooks/pre-commit'`
- `grep -q '^strict = true' pyproject.toml`

### Command exit codes

- `bash -n .githooks/pre-commit` returns 0
- `bash .githooks/pre-commit` returns 0

## observation contract

None; the hook's run is the check.

## rules

- 16: the folders mypy reads are named once, in `pyproject.toml`.

## done criteria

A commit that breaks mypy, the `BLE001` rule or the status rule in `examples/` is refused.

## notes

`strict = true` is in `[tool.mypy]`, so the flag is not lost with the argument. The comment over the old command goes with it, because it described that command.

Two checks of the hook, `check_package_names.py` and `check_string_loads.sh`, are rules for the library alone and stay so. The structure test reads the tree of `examples/` from a card of the closing group. The format, lint and comment checks read every tracked file already.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

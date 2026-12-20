---
id: 825
status: pending
phase: 5
pass_kind: functional
---

# Sprint 825 — the empty list of allowed globals goes

*Committed in substrate-ui.*

## scope

`tools/globalthis_allowed.txt`, an empty file and the only one of its folder, goes, with the code of `scripts/check_shape.py` that reads it and the folder's place in the root `tsconfig.json`. The report prints the counts it printed.

## prerequisites

- 821, 823 (leave `tsconfig.json` and `check_shape.py` as quoted here)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "What goes"
- `scripts/check_shape.py`
- `tsconfig.json`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `check_shape.py` prints the same names with the same counts. The list was empty, so it let no file pass.
- The root `tsconfig.json` takes in the same files: `tools/` holds no TypeScript.

## artifact contract

### Files created

- none

### Files modified

- `scripts/check_shape.py`, `tsconfig.json`
- `tools/globalthis_allowed.txt` goes

### Edits

1. Before any edit, in the shell that runs the last assertion: `uv run --project . python scripts/check_shape.py > "$TMPDIR/shape.before"`

2. `git rm tools/globalthis_allowed.txt`, and `rmdir tools` if the folder still stands

3. **`tsconfig.json`**. Old:

```json
  "include": ["src/renderer", "tools", "src/main/__tests__"]
```

New:

```json
  "include": ["src/renderer", "src/main/__tests__"]
```

4. **`scripts/check_shape.py`**, five edits.

The line goes:

```python
GLOBALTHIS_ALLOWED = "tools/globalthis_allowed.txt"
```

In `Check` the line goes:

```python
    allowed_file: str | None = None
```

In the check `globalthis_outside_allowed_list` the line goes:

```python
        allowed_file=GLOBALTHIS_ALLOWED,
```

The function goes, with the blank lines below it:

```python
def allowed_paths(check):
    if check.allowed_file is None:
        return set()
    return {line for line in Path(check.allowed_file).read_text().splitlines() if line}
```

In `count_of`. Old:

```python
    count = 0
    allowed = allowed_paths(check)
    for path in tracked_files(check.roots):
        if part is not None and path not in part:
            continue
        if not in_scope(path, check) or path in allowed:
            continue
```

New:

```python
    count = 0
    for path in tracked_files(check.roots):
        if part is not None and path not in part:
            continue
        if not in_scope(path, check):
            continue
```

5. `uv run --project . ruff format scripts/check_shape.py`

### Content assertions

- `test ! -e tools`
- `sh -c '! git grep -nE "globalthis_allowed|GLOBALTHIS_ALLOWED|allowed_paths|allowed_file" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md"'`
- The report is the one it was: `sh -c 'uv run --project . python scripts/check_shape.py | diff "$TMPDIR/shape.before" -'`

### Command exit codes

- `npm run --silent typecheck` returns 0
- `npx tsc -p harness` returns 0
- `uv run --project . ruff check scripts/check_shape.py` returns 0
- `uv run --project . ruff format --check scripts/check_shape.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0

## observation contract

The output of `check_shape.py` is compared before and after. No behavior of the app is touched.

## rules

- 11: code that answers for an empty file is code nobody uses.
- The form, "What goes": `tools/globalthis_allowed.txt`, empty. The plan lists it among the zero-byte files.

## done criteria

No empty file and no folder `tools/` is left, and the report of the shape says what it said.

## notes

The name `globalthis_outside_allowed_list` stays, because the name is printed and the two reports are compared by it. `app-scripts` archives the script as a finished study.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files and the one they read: one concept.

# Sprint 463 — the commit hook runs the structure test

---
id: 463
status: pending
phase: 1
pass_kind: architecture
---

## scope

`.githooks/pre-commit` runs `tests/test_structure.py`. The plan's gate for pass 1 asks for it "in the commit hook and CI"; CI runs it with the suite, and the hook runs no pytest today. The checkable property: the hook holds the gate and passes.

## prerequisites

- 460 (the library's tree is the target tree)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 1, "Gate"
- `.githooks/pre-commit`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every gate the hook runs today stays

## artifact contract

### Files created

- none

### Files modified

- `.githooks/pre-commit`

### Edits

Lines 51–54, old:

```bash
echo "pre-commit: lint-imports"
"$UV" run lint-imports > "$MYPY_LOG" 2>&1 || { tail -20 "$MYPY_LOG"; fail=1; }

echo "pre-commit: package names gate"
```

New:

```bash
echo "pre-commit: lint-imports"
"$UV" run lint-imports > "$MYPY_LOG" 2>&1 || { tail -20 "$MYPY_LOG"; fail=1; }

# The package's tree, names, faces, errors and docstrings (standards/python-form.md). About 1 s.
echo "pre-commit: structure test"
"$UV" run pytest tests/test_structure.py -q > "$MYPY_LOG" 2>&1 || { tail -20 "$MYPY_LOG"; fail=1; }

echo "pre-commit: package names gate"
```

### Content assertions

- `grep -qF '"$UV" run pytest tests/test_structure.py -q' .githooks/pre-commit` returns 0

### Command exit codes

- `bash -n .githooks/pre-commit` returns 0
- `bash .githooks/pre-commit` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Every commit runs the structure test, and the hook passes.

## notes

The structure test's failures are still expected ones when this card runs, so the gate passes; card 469 makes it strict. The test took 0.7 s on 2026-12-18. The hook writes the output to the temporary file the mypy and import gates already use. `.github/workflows/ci.yml` runs this hook and the whole suite, so CI needs no change.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

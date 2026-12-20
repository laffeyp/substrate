---
id: 404
status: pending
phase: 5
pass_kind: functional
---

# Sprint 404 — uncommitted example topologies are seen

*Committed in substrate-ui.*

## scope

The check for uncommitted changes of substrate reads `example_topologies/` in place of `examples/`, in `scripts/release.sh`, which refuses a release, and in `electron/main/build_commits.ts`, which marks the commit `+dirty`.

## prerequisites

- 1145 (completes the installation checks for the substrate that has the folder)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/release.sh`
- `electron/main/build_commits.ts`
- `electron/main/__tests__/build_commits.spec.ts`

## signal contract

### Emits

- none new; `APP_BOOTED` keeps its fields `app_commit` and `kernel_commit`

### Consumes

- the files under `context_files`

### Invariants

- Every other package of the wheel is under `src/`, which both already read.

## artifact contract

### Files created

- none

### Files modified

- `scripts/release.sh`
- `electron/main/build_commits.ts`

### Edits

Line numbers are those of `c8944615`.

**`scripts/release.sh`**, line 50. Old:

```bash
K_DIRTY="$(git -C "$KERNEL" status --porcelain -- src/ examples/ pyproject.toml)"
```

New:

```bash
K_DIRTY="$(git -C "$KERNEL" status --porcelain -- src/ example_topologies/ pyproject.toml)"
```

Line 56, the text it prints. Old:

```
"  substrate (src/, pyproject.toml):"
```

New:

```
"  substrate (src/, example_topologies/, pyproject.toml):"
```

**`electron/main/build_commits.ts`**, line 58. Old:

```ts
      "examples/",
```

New:

```ts
      "example_topologies/",
```

### Content assertions

- `sh -c '! grep -nE "[ \"]examples/" scripts/release.sh electron/main/build_commits.ts'`
- `test -d ../substrate/example_topologies`

### Command exit codes

- `uvx pre-commit@4.7.0 run shellcheck --files scripts/release.sh` returns 0
- `npx tsc -p electron --noEmit` returns 0
- `npx eslint electron/main/build_commits.ts` returns 0
- `npx prettier --check electron/main/build_commits.ts` returns 0
- `npx tsx --test electron/main/__tests__/build_commits.spec.ts` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`git status --porcelain -- <path>` prints nothing and exits 0 for a path that is not there, so the old name would hide a change without a word. The assertion shows that the folder is there.

## rules

- 12: the two checks keep their form; only the name changes.

## done criteria

A changed file of an example topology stops a release and marks a development build `+dirty`.

## notes

The test `build_commits.spec.ts` reads `Info.plist` fixtures and does not name the folder, so it does not change. The group `electron-main` moves the file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

---
id: 924
status: pending
phase: 5
pass_kind: docs
---

# Sprint 924 — the scratch folders say what they are

*Committed in substrate-ui.*

## scope

The description at the top of `harness/library/scratch_folders.ts` says what the module does and tells no history. No line of code changes.

## prerequisites

- 876

## context_files

- `../standards/python-form.md`, rule 8
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/library/scratch_folders.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the description changes.

## artifact contract

### Files created

- none

### Files modified

- `harness/library/scratch_folders.ts`

### Edits

Lines 3–6. Old:

```ts
// UI sprint 107: one fixture for every temp directory a gate makes. Each gate gives the app a fresh
// SUBSTRATE_HOME and profile (Meszaros, xUnit Test Patterns: Fresh Fixture) and removes them when
// the process exits (Fixture Teardown); before this, 16 of 18 call sites left their directory
// behind and $TMPDIR held 69 of them. SHAKEOUT_KEEP_SCRATCH=1 keeps them for a post-mortem.
```

New:

```ts
// Every temporary folder a gate makes. Each gate gives the app a fresh SUBSTRATE_HOME and profile
// (Meszaros, xUnit Test Patterns: Fresh Fixture), and the folders are removed when the process
// exits (Fixture Teardown). SHAKEOUT_KEEP_SCRATCH=1 keeps them for a post-mortem.
```

### Content assertions

- `sh -c '! grep -nEi "sprint" harness/library/scratch_folders.ts'`
- `grep -q "^// Every temporary folder a gate makes\." harness/library/scratch_folders.ts`

### Command exit codes

Each returns 0:

- `uv run --project . python scripts/checks/check_code_unchanged.py HEAD`, before the commit
- `npm run typecheck`
- `npx tsc -p harness`
- `npx eslint harness/library/scratch_folders.ts`
- `npx prettier --check harness/library/scratch_folders.ts`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/library/scratch_folders.ts`
- `uv run --project . python scripts/checks/check_gate_index.py`
- `npx tsx --test harness/library/person_state.spec.ts harness/library/launch.spec.ts`

## observation contract

None; no code changes, and `check_code_unchanged.py` proves it.

## rules

- 8: one description of what the module does, with no sprint.

## done criteria

The description is true of the code as it stands and names no sprint.

## notes

none

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

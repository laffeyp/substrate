---
id: 696
status: pending
phase: 5
pass_kind: docs
---

# Sprint 696 — two specs of main tell no history

*Committed in substrate-ui.*

## scope

The opening text of `src/main/__tests__/build_commits.spec.ts` says what the spec checks, without the sprint and without a path that has been gone since the file became TypeScript. The name of one test in `src/main/__tests__/invariants_t4.spec.ts` loses its sprint. No assertion changes.

## prerequisites

- 691 (puts both files where they are)

## context_files

- `../standards/python-form.md`, rules 8 and 21
- `../sdd-kit-3/AGENTS.md`
- `src/main/__tests__/build_commits.spec.ts`, lines 1–8
- `src/main/__tests__/invariants_t4.spec.ts`, line 38

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- The three tests of the one file and the three of the other stay, with every assertion.

## artifact contract

### Files created

- none

### Files modified

- `src/main/__tests__/build_commits.spec.ts`
- `src/main/__tests__/invariants_t4.spec.ts`

### Edits

1. **`src/main/__tests__/build_commits.spec.ts`**. Old:

```ts
// The commits a packaged build reports on APP_BOOTED (electron/build_commits.js, sprint 354), read
// from Info.plist fixtures: a kernel built from committed source, one built from uncommitted
// changes (fetch-python-runtime.sh marks it not releasable), and a plist without the keys.
```

New:

```ts
// The commits a packaged build reports on APP_BOOTED, read from Info.plist fixtures: a kernel built
// from committed source, one built from uncommitted changes (fetch-python-runtime.sh marks it not
// releasable), and a plist without the keys.
```

2. **`src/main/__tests__/invariants_t4.spec.ts`**. Old:

```ts
test("T4: rows the window leaves undrawn break nothing while the latest row is drawn (sprint 529)", () => {
```

New:

```ts
test("T4: rows the window leaves undrawn break nothing while the latest row is drawn", () => {
```

### Content assertions

- `sh -c '! grep -nE "[Ss]print|build_commits\.js" src/main/__tests__/build_commits.spec.ts src/main/__tests__/invariants_t4.spec.ts'`
- `sh -c 'for spec in build_commits invariants_t4; do test "$(grep -c "^test(" "src/main/__tests__/$spec.spec.ts")" -eq 3 || exit 1; done'`

### Command exit codes

- `npm run --silent typecheck` returns 0
- `npx eslint src/main/__tests__/build_commits.spec.ts src/main/__tests__/invariants_t4.spec.ts` returns 0
- `npx prettier --check src/main/__tests__/build_commits.spec.ts src/main/__tests__/invariants_t4.spec.ts` returns 0
- `npx tsx --test src/main/__tests__/build_commits.spec.ts src/main/__tests__/invariants_t4.spec.ts` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: no history in the opening text.
- 21: a test is named for the behavior it checks.

## done criteria

Neither file names a sprint, and its tests pass.

## notes

The other specs of the folder name no sprint. `sender_check.spec.ts` and `service_write_mode.spec.ts` name the command that runs them, and card 691 gives that line its new path.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

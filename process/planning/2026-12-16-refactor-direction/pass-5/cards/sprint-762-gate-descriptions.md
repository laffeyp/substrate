# Sprint 762 — two gates name the pane grid

```yaml
---
id: 762
status: pending
phase: 5
pass_kind: docs
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

The descriptions at the top of `harness/shakeout/fanout_and_polls.ts` and `harness/shakeout/close_and_cancel.ts` name three methods of `App.tsx` that card 756 moved. They name `web/window/pane_grid.ts`.

## prerequisites

- 756

## context_files

- `../sdd-kit-3/AGENTS.md`
- the two files, their first 30 lines
- `web/window/pane_grid.ts`, as card 756 leaves it

## signal contract

### Emits

none

### Consumes

- the files above

### Invariants

- Only the description changes; no line of code does.

## artifact contract

### Files created

- none

### Files modified

`harness/shakeout/fanout_and_polls.ts`, lines 11–14:

```ts
//   - each delegate child opens a pane that attaches by session (attachExisting, App.tsx
//     openSessionPane: a stream, a manifest, a runs read, a graph read, a language read; S02) and
//     each run opens a pane that attaches by path (attachRun, App.tsx openRunPanes,
//     streamRecordByPath; S01). Each is one more stream in the pool of six.
```

become

```ts
//   - each delegate child opens a pane that attaches by session (attachExisting, pane_grid.ts
//     openDelegate: a stream, a manifest, a runs read, a graph read, a language read; S02) and
//     each run opens a pane that attaches by path (attachRun, pane_grid.ts openRun,
//     streamRecordByPath; S01). Each is one more stream in the pool of six.
```

`harness/shakeout/close_and_cancel.ts`, line 22: `// (App.tsx closePaneNow), which would end a held POST /turn and hide the result, so the held` becomes `// (pane_grid.ts close), which would end a held POST /turn and hide the result, so the held`.

### Content assertions

- `sh -c '! grep -nE "App\.tsx" harness/shakeout/fanout_and_polls.ts harness/shakeout/close_and_cancel.ts'`

### Command exit codes

Each returns 0:

- `npx prettier --check harness/shakeout/fanout_and_polls.ts harness/shakeout/close_and_cancel.ts`
- `npx eslint harness/shakeout/fanout_and_polls.ts harness/shakeout/close_and_cancel.ts`

## observation contract

Not applicable: no code changes.

## done criteria

The two descriptions name code that is there.

## notes

none

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Two files, one concept.

# Sprint 763 — two descriptions say who does it now

```yaml
---
id: 763
status: pending
phase: 5
pass_kind: docs
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

The descriptions at the top of `web/app/derive/app_inputs.ts` and `web/app/state/picker.ts` say that `App` compares the snapshots, reads them in `computeViews` and holds the picker's actions. Cards 755, 757 and 760 gave these to `PaneSnapshots`, `App.publish` and `PanePicker`. The two descriptions say so.

## prerequisites

- 760

## context_files

- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/derive/app_inputs.ts`, `web/app/state/picker.ts`
- `web/window/pane_snapshots.ts`, `web/window/run_initials/pane_picker.ts`

## signal contract

### Emits

none

### Consumes

- the files above

### Invariants

- Only the description of each file changes; no line of code does.

## artifact contract

### Files created

- none

### Files modified

`web/app/derive/app_inputs.ts`, lines 3–15, become

```ts
// What the window draws from the pane snapshots. From them App draws only a thin projection: for
// each pane whether it shows a session and its driver, name, connection and turn state, and for the
// focused pane the stream (rawEnvelopes, topologyGraph, language) and the fields the picker and the
// top bar read. A pane without the focus that streams thousands of ToolProgress envelopes changes
// none of that.
//
// appInputs names exactly those fields; sameAppInputs compares them, so that
// web/window/pane_snapshots.ts changes the window's state only when one changed. The focused pane's
// rawEnvelopes grows in place, so it compares by its version, which the controller raises when a
// batch appends or a patch replaces the array, and by reference, which changes when another session
// or pane's array stands in; the scalar fields compare by value. No React import; no side effects.
```

`web/app/state/picker.ts`, lines 3–7, become

```ts
// What each unbound pane's picker shows. App holds the picker's state (the armed folder, the lit
// rows, the open groups); web/window/run_initials/pane_picker.ts works out each unbound pane's view
// from it, rows and handlers included, and App writes the views here after each commit.
// web/window/RunInitialsForm.tsx draws them.
```

### Content assertions

- `sh -c '! grep -nE "computeViews|publish\(\)|sprint" web/app/derive/app_inputs.ts web/app/state/picker.ts'`

### Command exit codes

Each returns 0:

- `npx prettier --check web/app/derive/app_inputs.ts web/app/state/picker.ts`
- `npx eslint web/app/derive/app_inputs.ts web/app/state/picker.ts`
- `npx tsx --test web/app/__tests__/app_inputs.spec.ts`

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

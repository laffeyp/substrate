# Sprint 749 — a click that stops at a row's arrow

```yaml
---
id: 749
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Move: the function `stop`, which keeps a click on a picker row's arrow from reaching what is behind it, leaves `web/app/App.tsx` for `web/window/run_initials/stop_click.ts`, as `stopClick`. The model column and the workspace column both call it, and each becomes a module of its own in the cards that follow.

## prerequisites

- 748

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `web/app/App.tsx`, as card 748 leaves it
- `web/window/RunInitialsForm.tsx`, whose arrows pass the event

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- A key that opens a row calls the same handler with no event, and nothing fails.

## artifact contract

### Files created

`web/window/run_initials/stop_click.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// Keeps a click on a picker row's arrow from reaching what is behind the arrow. A key opens the same
// row with no event.

export function stopClick(event: unknown): void {
  const click = event as { stopPropagation?: () => void } | undefined;
  click?.stopPropagation?.();
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the constant `stop`.
2. `stop(ev);` becomes `stopClick(ev);` in two places: `modelHalfRows` and `wsPickerRows`.
3. Before the import from `"../window/run_initials/workspace_rows"` add `import { stopClick } from "../window/run_initials/stop_click";`.

Settings the move takes with it:

4. `.dependency-cruiser-known-violations.json`: add, last in the list (card 752 takes it away):

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/run_initials/stop_click.ts",
    "unresolvedTo": "../window/run_initials/stop_click",
    "dependencyTypes": [
      "local",
      "import"
    ],
    "rule": {
      "severity": "error",
      "name": "window-only-from-entry"
    }
  }
```

### Content assertions

- `grep -q "export function stopClick" web/window/run_initials/stop_click.ts`
- `sh -c '! grep -nE "const stop |[^a-zA-Z]stop\(" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/run_initials/stop_click.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/run_initials/stop_click.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

## observation contract

At the close of the pass: the gates `model_down_drills` and `left_folds_parent`.

## done criteria

`stopClick` is the one function that stops such a click.

## notes

none

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

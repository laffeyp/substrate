# Sprint 740 — the window's way to its controllers

```yaml
---
id: 740
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Function: `vmOf` and `ctlOf`, by which `App` reaches the pane registry that the boot script leaves on `window.__vm`, leave `web/app/App.tsx` for `web/window/pane_registry.ts`, as `paneRegistry` and `controllerOf`. The cards that follow take pieces out of `App` that use both.

## prerequisites

- 739

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `web/app/App.tsx`, as card 739 leaves it
- `web/controller/index.ts`
- `web/window/boot.ts`, line 58, which sets the global

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- The global `window.__vm`, which the gates read, is neither renamed nor set here. It is read at each call, as before.

## artifact contract

### Files created

`web/window/pane_registry.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The pane registry the boot script leaves on `window.__vm`, and a pane's controller in it.

import type { PaneRegistry, RunController } from "../controller";

export const paneRegistry = (): PaneRegistry | undefined =>
  (window as unknown as { __vm?: PaneRegistry }).__vm;

export const controllerOf = (paneId: number): RunController | undefined =>
  paneRegistry()?.get(paneId);
```

### Files modified

`web/app/App.tsx`:

1. Delete the constants `vmOf` and `ctlOf`.
2. Replace every `vmOf()` with `paneRegistry()` and every `ctlOf(` with `controllerOf(`.
3. Delete the imports `import type { PaneRegistry } from "../controller/binding/pane_registry";` and `import type { RunController } from "../controller/run_controller";`.
4. After the import from `"../window/app_state"` add `import { controllerOf, paneRegistry } from "../window/pane_registry";`.

Settings the move takes with it:

5. `.dependency-cruiser-known-violations.json`: add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/pane_registry.ts",
    "unresolvedTo": "../window/pane_registry",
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

- `grep -q "export const paneRegistry" web/window/pane_registry.ts`
- `sh -c '! grep -nE "vmOf|ctlOf|__vm" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/pane_registry.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/pane_registry.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

No spec mounts `App`.

## observation contract

At the close of the pass: the gates `pane_signals` and `attach_existing`.

## done criteria

`App` names neither `window.__vm` nor a module of `web/controller/` other than its index.

## notes

`first_run.ts`, `records_page.ts`, `studio_page.ts` and `Dialogs.tsx` each read `window.__vm` through a narrow type of their own, so that a spec can stand a small object in its place. They are not changed.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

# Sprint 738 — the window's state and what is read from it

```yaml
---
id: 738
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class, its first step: the types of `App`'s state, and the functions that only read that state, leave `web/app/App.tsx` for `web/window/app_state.ts`. The pieces that later cards take out of `App` read the state through this module and change it through `AppHost`, the two members of a React component they need.

## prerequisites

- 737

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 737 leaves it
- `web/surface/tiling.ts`, `web/window/open_view.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- Every field of the state keeps its name, its type and its starting value.

## artifact contract

### Files created

`web/window/app_state.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The window's state as App holds it, and what is read from it: the panes with their forms, the
// grid they stand in, the open view, the top bar's open card, the open rows of the picker, and the
// last snapshot of each pane's controller.

import type * as React from "react";
import type { PaneView, SessionRow } from "../controller";
import type { Cell } from "../surface/tiling";
import { PaneDrawnPickerLine } from "../vocabulary/signals.gen";
import type { ViewState } from "./open_view";

export interface Armed {
  ws: string;
  isDefault: boolean;
}

export interface AppPane extends Cell {
  name: string;
  driver: string | null;
  unbound: boolean;
  editing: boolean;
  nameVal: string;
  wsQ: string;
  armed: Armed | null;
  pickerHalf: PaneDrawnPickerLine;
  wsSelIdx: number;
  modelSelIdx: number | null;
  guidanceSel?: number;
  lengthSel?: number;
  toneSel?: number;
  guidance?: string | null;
  length?: string;
  tone?: string;
  ws?: string;
  shape?: string;
  runRoot?: string;
  childSid?: string;
}

type Snapshots = Record<number, PaneView>;

export interface AppState {
  vs: ViewState;
  panes: AppPane[];
  focused: number;
  cols: number;
  rows: number;
  colW: number[];
  rowW: number[];
  ddFor: number | null;
  wsFor: number | null;
  driverExpandedGroups: Record<string, boolean>;
  driverExpandedCli: string | null;
  driverExpandedFamily: string | null;
  pickerExpandedWs: Record<string, boolean>;
  pickerPagedByWs: Record<string, { rows: SessionRow[]; total: number }>;
  controllerSnapshots: Snapshots;
  winW: number;
  metaSplit: number;
}

export type AppHost = Pick<React.Component<object, AppState>, "state" | "setState">;

export const newPaneFields = (id: number): AppPane => ({
  id,
  col: 1,
  row: 1,
  cw: 1,
  rh: 1,
  name: "pane-" + id,
  driver: null,
  unbound: true,
  editing: false,
  nameVal: "",
  wsQ: "",
  armed: null,
  pickerHalf: PaneDrawnPickerLine.WS,
  wsSelIdx: 0,
  modelSelIdx: null,
});

export const paneOf = (state: AppState, paneId: number): AppPane | undefined =>
  state.panes.find((pane) => pane.id === paneId);

export const focusedPane = (state: AppState): AppPane =>
  paneOf(state, state.focused) ?? state.panes[0];

export const snapshotOf = (state: AppState, paneId: number): PaneView | undefined =>
  state.controllerSnapshots[paneId];

export const paneTitle = (state: AppState, pane: AppPane): string =>
  snapshotOf(state, pane.id)?.sessionName || pane.name;

export const showsBinding = (pane: AppPane, snapshots: Snapshots): boolean =>
  !pane.unbound || !!snapshots[pane.id]?.sessionId;

export function showsPicker(state: AppState, paneId: number): boolean {
  const pane = paneOf(state, paneId);
  return !!pane && !showsBinding(pane, state.controllerSnapshots);
}

export function patchPane(host: AppHost, paneId: number, patch: Partial<AppPane>): void {
  host.setState((state) => ({
    panes: state.panes.map((pane) => (pane.id === paneId ? { ...pane, ...patch } : pane)),
  }));
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the interface `Armed`, the interface `AppPane`, the type `Snapshots`, the interface `AppState`, and the constants `newPaneFields` and `showsBinding`. The type `PickerHalf` and the type `SelKey` stay.
2. Delete the methods `snap`, `setPane`, `pane` and `paneTitle`.
3. Replace, everywhere in the file, in this order:

| Old text | New text |
| --- | --- |
| `this.pane(state.focused) ?? state.panes[0]` (2 places: `computeViews`, `render`) | `focusedPane(state)` |
| `this.pane(s.focused) ?? s.panes[0]` (`publish`) | `focusedPane(s)` |
| `this.pane(` | `paneOf(this.state, ` |
| `this.snap(` | `snapshotOf(this.state, ` |
| `this.setPane(` | `patchPane(this, ` |
| `this.paneTitle(` | `paneTitle(this.state, ` |

4. The same question, whether a pane shows its picker, is asked in three places. In `openKey`, the lines

```tsx
    const fp = paneOf(this.state, s.focused);
    const fsnap = snapshotOf(this.state, s.focused);
    if (fp && fp.unbound && !(fsnap && fsnap.sessionId) && s.vs.view === "panes") {
      void this.pickFolder(fp.id);
```

become

```tsx
    if (showsPicker(s, s.focused) && s.vs.view === "panes") {
      void this.pickFolder(s.focused);
```

In `toggleMeta`, the lines

```tsx
    if (!metaBase(s.vs)) {
      const fp = paneOf(this.state, s.focused);
      const fs = snapshotOf(this.state, s.focused);
      if (fp && fp.unbound && !(fs && fs.sessionId)) return;
    }
```

become `    if (!metaBase(s.vs) && showsPicker(s, s.focused)) return;`. In `onKey`, the line `      pickerFocused: !!(fp && fp.unbound && !(fsnap && fsnap.sessionId)),` becomes `      pickerFocused: showsPicker(s, s.focused),`.

5. Imports: delete `type Cell,` from the import of `"../surface/tiling"` and `type ViewState,` from the import of `"../window/open_view"`. After the import of `"../window/first_run"` add

```tsx
import {
  focusedPane,
  newPaneFields,
  paneOf,
  paneTitle,
  patchPane,
  showsBinding,
  showsPicker,
  snapshotOf,
  type AppPane,
  type AppState,
  type Armed,
} from "../window/app_state";
```

Settings the move takes with it:

6. `.dependency-cruiser-known-violations.json`: add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/app_state.ts",
    "unresolvedTo": "../window/app_state",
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

7. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes the size `scripts/check_file_size.py` prints, about 2080.

### Content assertions

- `grep -q "export interface AppState" web/window/app_state.ts`
- `sh -c '! grep -nE "this\.(pane|snap|setPane|paneTitle)\(|interface (AppState|AppPane|Armed)" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/app_state.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/app_state.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/app/__tests__/app_inputs.spec.ts`

No spec mounts `App`.

## observation contract

At the close of the pass: the gates `pane_signals`, `view_signals`, `key_signals` and `naming_sessions`.

## done criteria

The state's types and readers are in `web/window/app_state.ts`, once, and `App` imports them.

## notes

`showsPicker` is the negation of `showsBinding` for a pane that exists: `unbound && !sessionId` against `!unbound || !!sessionId`. The module is in `web/window/` and not in `web/app/state/` because the state's type names `ViewState` of `web/window/open_view.ts`, and the rule `window-only-from-entry` lets no module of `web/app/` import the window. The fields keep their names because every piece still in `App` reads them.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

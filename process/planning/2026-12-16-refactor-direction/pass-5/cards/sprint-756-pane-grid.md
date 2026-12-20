# Sprint 756 — the grid of panes

```yaml
---
id: 756
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: what adds, removes, places and sizes the window's panes leaves `web/app/App.tsx` for the class `PaneGrid` in `web/window/pane_grid.ts`: a split, a close, the panes that a session's runs and delegates open, the drag of a gutter, the grid the design tool asks for, and the view that `PanesView` draws. `web/surface/tiling.ts` still holds the arithmetic.

## prerequisites

- 755

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/app/App.tsx`, as card 755 leaves it
- `web/surface/tiling.ts`, `web/app/state/panes.ts`
- `web/window/app_state.ts`, `web/window/pane_registry.ts`, `web/window/pane_signals.ts`, `web/window/view_changes.ts`
- `web/controller/record_view/notice_rows.ts`, lines 34–52, and `web/controller/input/slash_commands.ts`, lines 317–321, which send `RUN_STARTED` and `RUN_FOCUS_REQUESTED`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- A pane's id is never used twice in a window. Eight panes is the most.
- A run's or a delegate's pane opens beside its caller; one that is already open takes the focus.
- A `RUN_STARTED` more than 60 seconds old, as a resumed record replays, opens nothing.

## artifact contract

### Files created

`web/window/pane_grid.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The window's grid of panes: splitting one, closing one, opening a pane beside its caller for each
// run or delegate a session starts, dragging a gutter, and the view the panes area draws. The
// arithmetic of the tracks is web/surface/tiling.ts.

import type { PanesView } from "../app/state/panes";
import type { PaneEvent } from "../controller";
import {
  closePane,
  dragCols,
  dragRows,
  gutterStops,
  MAX_PANES,
  splitPane,
  trackList,
  type Grid,
  type SplitDir,
} from "../surface/tiling";
import { PaneFocusedCause, ViewChangedCause } from "../vocabulary/signals.gen";
import {
  newPaneFields,
  showsBinding,
  type AppHost,
  type AppPane,
  type AppState,
} from "./app_state";
import { show } from "./open_view";
import { controllerOf, paneRegistry } from "./pane_registry";
import type { PaneSignals } from "./pane_signals";
import type { ViewChanges } from "./view_changes";

interface PaneOpening {
  caller: number;
  shown: AppPane | undefined;
  refusal: string;
  fields: Partial<AppPane>;
  attach: (paneId: number) => void;
}

type Press = { preventDefault(): void };

const REPLAYED_AFTER_SECONDS = 60;

const gridOf = ({ cols, rows, colW, rowW }: AppState): Grid => ({ cols, rows, colW, rowW });
const textOr = (value: unknown, missing: string): string =>
  typeof value === "string" && value ? value : missing;
const weightsOf = (count: number, weights: readonly number[]): number[] =>
  Array.from({ length: count }, (_, at) => weights[at] || 1);

function isReplayed(startedAt: unknown): boolean {
  return typeof startedAt === "number" && Date.now() / 1000 - startedAt > REPLAYED_AFTER_SECONDS;
}

export class PaneGrid {
  private readonly host: AppHost;
  private readonly paneSignals: PaneSignals;
  private readonly viewChanges: ViewChanges;
  private nextId = 2;
  private gutter: { axis: "col" | "row"; at: number } | null = null;

  constructor(host: AppHost, paneSignals: PaneSignals, viewChanges: ViewChanges) {
    this.host = host;
    this.paneSignals = paneSignals;
    this.viewChanges = viewChanges;
  }

  split(dir: SplitDir, fields?: Partial<AppPane>, onMade?: (paneId: number) => void): void {
    if (this.host.state.panes.length >= MAX_PANES) return;
    this.viewChanges.causedBy(ViewChangedCause.SPLIT);
    const fresh = { ...this.newPane(), ...fields };
    let madeId: number | null = null;
    this.host.setState(
      (state) => {
        const split = splitPane(gridOf(state), state.panes, state.focused, dir, fresh);
        if (!split) return null;
        madeId = split.made.id;
        return { ...split.grid, panes: split.panes, focused: split.made.id, vs: show("panes") };
      },
      () => {
        if (madeId === null) return;
        paneRegistry()?.setActive(madeId);
        onMade?.(madeId);
      },
    );
  }

  close(paneId: number): void {
    if (this.host.state.panes.length <= 1) return;
    const controller = controllerOf(paneId);
    if (controller?.snapshot().sessionId)
      controller.attach.endSession("user_close").catch(() => undefined);
    paneRegistry()?.drop(paneId);
    this.host.setState((state) => {
      const closed = closePane(gridOf(state), state.panes, paneId);
      return closed ? { ...closed.grid, panes: closed.panes, focused: closed.focused } : null;
    });
  }

  fill(cols: number, rows: number): void {
    const { state } = this.host;
    const wanted = cols * rows;
    const panes = state.panes.slice(0, Math.max(1, wanted));
    while (panes.length < wanted) {
      const made = this.newPane();
      this.paneSignals.opensAtStart(made.id);
      panes.push(made);
    }
    this.host.setState({
      cols,
      rows,
      colW: weightsOf(cols, state.colW),
      rowW: weightsOf(rows, state.rowW),
      panes,
    });
  }

  openFor(event: PaneEvent): void {
    const { paneId, payload } = event;
    if (event.tag === "RUN_STARTED" && !isReplayed(payload.t)) this.openRun(paneId, payload);
    else if (event.tag === "RUN_FOCUS_REQUESTED") this.openRun(paneId, payload);
    else if (event.tag === "DELEGATE_CHILD_STARTED")
      this.openDelegate(paneId, textOr(payload.session_id, ""));
  }

  drag(movementX: number, movementY: number): void {
    if (!this.gutter) return;
    const { colW, rowW, winW } = this.host.state;
    const { axis, at } = this.gutter;
    if (axis === "col") this.host.setState({ colW: dragCols(colW, at, movementX, winW) });
    else this.host.setState({ rowW: dragRows(rowW, at, movementY) });
  }

  release(): void {
    this.gutter = null;
  }

  view(fontSize: number): PanesView {
    const { state } = this.host;
    const { panes, focused, colW, rowW, controllerSnapshots } = state;
    return {
      cols: trackList(colW),
      rows: trackList(rowW),
      fontSize,
      panes: panes.map((pane) => ({
        id: pane.id,
        gridCol: `${pane.col} / span ${pane.cw}`,
        gridRow: `${pane.row} / span ${pane.rh}`,
        opacity: panes.length > 1 && pane.id !== focused ? ".55" : "1",
        session: showsBinding(pane, controllerSnapshots),
        focus: () => {
          this.paneSignals.focusedBy(PaneFocusedCause.CLICK);
          this.host.setState({ focused: pane.id });
        },
      })),
      colGutters: gutterStops(colW).map((left, index) => ({
        left,
        grab: (press) => this.grab("col", index + 1, press),
      })),
      rowGutters: gutterStops(rowW).map((top, index) => ({
        top,
        grab: (press) => this.grab("row", index + 1, press),
      })),
    };
  }

  private grab(axis: "col" | "row", at: number, press?: Press): void {
    press?.preventDefault();
    this.gutter = { axis, at };
  }

  private newPane(): AppPane {
    const id = Math.max(this.nextId, ...this.host.state.panes.map((pane) => pane.id + 1));
    this.nextId = id + 1;
    const catalog = paneRegistry()?.spawn(id).catalog;
    catalog?.loadDriverRoster().catch(() => undefined);
    catalog?.loadBundleRoster().catch(() => undefined);
    catalog?.loadRecentWorkspaces().catch(() => undefined);
    return newPaneFields(id);
  }

  private openRun(caller: number, run: Record<string, unknown>): void {
    const runId = textOr(run.run_id, "");
    const topology = textOr(run.topology, "");
    for (const session of (run.sessions ?? []) as { record_root?: unknown }[]) {
      const root = textOr(session.record_root, "");
      if (!root) continue;
      this.openBeside({
        caller,
        shown: this.host.state.panes.find((pane) => pane.runRoot === root),
        refusal: `run ${runId}: eight panes are open; close one, then /run focus ${runId}`,
        fields: { name: `${topology} ${runId}`, runRoot: root },
        attach: (paneId) => {
          controllerOf(paneId)
            ?.attach.attachRun(root, topology || "run", runId)
            .catch(() => undefined);
        },
      });
    }
  }

  private openDelegate(caller: number, sessionId: string): void {
    if (!sessionId) return;
    this.openBeside({
      caller,
      shown: this.host.state.panes.find((pane) => pane.childSid === sessionId),
      refusal: `delegate child ${sessionId}: eight panes are open; close one to see it`,
      fields: { name: "delegate " + sessionId.slice(2, 10), childSid: sessionId },
      attach: (paneId) => {
        controllerOf(paneId)
          ?.attach.attachExisting(sessionId)
          .catch(() => undefined);
      },
    });
  }

  private openBeside({ caller, shown, refusal, fields, attach }: PaneOpening): void {
    if (shown) {
      this.paneSignals.focusedBy(PaneFocusedCause.OPEN);
      this.host.setState({ focused: shown.id });
      paneRegistry()?.setActive(shown.id);
      return;
    }
    if (this.host.state.panes.length >= MAX_PANES) {
      controllerOf(caller)?.port.appendNote(refusal, true);
      return;
    }
    this.paneSignals.focusedBy(PaneFocusedCause.OPEN);
    this.host.setState({ focused: caller }, () =>
      this.split("right", { unbound: false, ws: "", shape: "flat", ...fields }, attach),
    );
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the fields `nextId` and `gut` and the methods `newPane`, `closePaneNow`, `openRunPanes`, `openSessionPane` and `split`. After the field `panePicker` add `private readonly paneGrid = new PaneGrid(this, this.paneSignals, this.viewChanges);`.
2. In `componentDidMount`:
   - `this.closePaneNow(this.state.focused);` becomes `this.paneGrid.close(this.state.focused);`;
   - the statements from `const vm = paneRegistry();` that stands after the `onCommand` subscription through the end of `if (vm) this.offs.push( ... );` become

```tsx
    const registry = paneRegistry();
    if (registry) this.offs.push(registry.onEvent((ev) => this.paneGrid.openFor(ev)));
```

   - the listener for `mousemove`, whole, becomes

```tsx
    this.listen(window, "mousemove", ((ev: MouseEvent) =>
      this.paneGrid.drag(ev.movementX, ev.movementY)) as EventListener);
```

   - the listener for `mouseup`, whole, becomes `this.listen(window, "mouseup", () => this.paneGrid.release());`.
3. In `onKey`, `this.split(action.dir);` becomes `this.paneGrid.split(action.dir);`.
4. In `didUpdate` the body of the first `if` after the three `changed(...)` tests, from `const cols = pc || state.cols,` through `this.setState({ cols, rows, colW, rowW, panes });`, becomes `this.paneGrid.fill(pc || state.cols, pr || state.rows);`.
5. In `computeViews` the assignment `this.panesView = { ... };`, whole, becomes `this.panesView = this.paneGrid.view(transcriptSize);`, and the constant `session` is deleted.
6. Imports: delete the import from `"../surface/tiling"`, whole; take `type AppPane` out of the import of `"../window/app_state"` and `PaneFocusedCause` out of the import of `"../vocabulary/signals.gen"`. Before the import of `PaneSignals` add `import { PaneGrid } from "../window/pane_grid";`.

Settings the move takes with it:

7. `.dependency-cruiser-known-violations.json`: add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/pane_grid.ts",
    "unresolvedTo": "../window/pane_grid",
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

8. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes the size `scripts/check_file_size.py` prints, about 665.
9. `scripts/dead_code_baseline.json`: delete the object whose `"file"` is `web/controller/index.ts` and whose `"symbol"` is `PaneEvent`. `pane_grid.ts` is the first module to import the type from the index, so knip no longer reports it, and the check fails on an entry that matches nothing.

### Content assertions

- `grep -q "export class PaneGrid" web/window/pane_grid.ts`
- `sh -c '! grep -nE "splitPane|openRunPanes|openSessionPane|closePaneNow|nextId|gutterStops" web/app/App.tsx'`
- `sh -c '! grep -n "\"symbol\": \"PaneEvent\"" scripts/dead_code_baseline.json'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/pane_grid.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/pane_grid.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/surface/__tests__/tiling.spec.ts`

## observation contract

At the close of the pass: the gates `pane_grid`, `split_returns_to_panes`, `run_panes`, `delegate_pane`, `close_and_cancel`, `fanout_and_polls`, `transcript_root_kept`, `menu_commands` and `pane_signals`.

## done criteria

Only `PaneGrid` changes the number, the place or the size of the panes.

## notes

`splitPane` itself refuses a ninth pane, so the second test of the count inside the old change of state is not written again. The two senders of a run's event give `run_id` and `topology` as strings always, so `textOr` gives the same text the old `String(...)` gave. The drag ignores a move when no gutter is held, as before.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

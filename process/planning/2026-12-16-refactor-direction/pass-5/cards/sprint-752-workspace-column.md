# Sprint 752 — the picker's workspace column

```yaml
---
id: 752
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: the rows of the picker's workspace column with what a click on each does, `App.wsPickerRows`, leave `web/app/App.tsx` for the class `WorkspaceColumn` in `web/window/run_initials/workspace_column.ts`: a folder is armed, a row opens on its sessions, a session is attached to the pane.

## prerequisites

- 751

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 751 leaves it
- `web/window/run_initials/workspace_rows.ts`, `web/window/run_initials/picker_actions.ts`, `web/window/pane_signals.ts`, `web/window/app_state.ts`
- `web/app/state/picker.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- A row's sessions are fetched once, the first time it opens, five at the most.

## artifact contract

### Files created

`web/window/run_initials/workspace_column.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The picker's workspace column: its rows as the form draws them, and what a click does. A folder
// is armed, a row opens on the sessions in it, and a session is attached to the pane.

import type { WsRowView, WsSessionView } from "../../app/state/picker";
import type { SessionRow, WorkspaceRow } from "../../controller";
import { PaneBoundHow } from "../../vocabulary/signals.gen";
import { patchPane, type AppHost, type AppPane } from "../app_state";
import { paneRegistry } from "../pane_registry";
import type { PaneSignals } from "../pane_signals";
import type { PickerActions } from "./picker_actions";
import { stopClick } from "./stop_click";
import {
  ROW_SESSIONS,
  workspaceRows,
  type PickerRow,
  type PickerSession,
  type RowKind,
} from "./workspace_rows";

export interface WorkspaceColumnRow extends WsRowView {
  kind: RowKind;
  expandable: boolean;
}

const lightOf = (isLit: boolean) => (isLit ? "#2e3138" : "transparent");

export class WorkspaceColumn {
  private readonly host: AppHost;
  private readonly actions: PickerActions;
  private readonly paneSignals: PaneSignals;

  constructor(host: AppHost, actions: PickerActions, paneSignals: PaneSignals) {
    this.host = host;
    this.actions = actions;
    this.paneSignals = paneSignals;
  }

  rows(pane: AppPane, recentWorkspaces: readonly WorkspaceRow[]): WorkspaceColumnRow[] {
    if (!pane.unbound) return [];
    const { state } = this.host;
    const { rows } = workspaceRows({
      recentWorkspaces,
      inherit: this.inherited(pane),
      typed: pane.wsQ,
      armed: pane.armed,
      pickerHalf: pane.pickerHalf,
      sel: pane.wsSelIdx,
      expanded: state.pickerExpandedWs,
      paged: state.pickerPagedByWs,
    });
    return rows.map((row) => this.columnRow(pane, row));
  }

  private inherited(pane: AppPane): { path: string; name: string } | null {
    const other = this.host.state.panes.find(
      (candidate) => candidate.id !== pane.id && !candidate.unbound && !!candidate.ws,
    );
    return other?.ws ? { path: other.ws, name: other.name } : null;
  }

  private columnRow(pane: AppPane, row: PickerRow): WorkspaceColumnRow {
    return {
      kind: row.kind,
      path: row.path,
      meta: row.meta,
      key: row.key,
      expanded: row.expanded,
      expandable: row.expandable,
      c: row.lit ? "#e2e5e9" : "#b9bec5",
      bg: lightOf(row.lit),
      litAttr: row.lit ? "1" : "0",
      chevron: row.expandable ? (row.expanded ? "▾" : "▸") : " ",
      toggleExpand: (event) => {
        if (!row.expandable) return;
        stopClick(event);
        this.toggle(row.expandKey);
      },
      sessions: row.sessions.map((session) => this.sessionRow(pane, session)),
      pick: () => this.pick(pane.id, row),
    };
  }

  private sessionRow(pane: AppPane, session: PickerSession): WsSessionView {
    return {
      name: session.name,
      driver: session.driver,
      statusLabel: session.statusLabel,
      dotColor: session.dotColor,
      sessionIdShort: session.idShort,
      pick: () => this.attach(pane, session.row),
      bg: lightOf(session.lit),
      litAttr: session.lit ? "1" : "0",
    };
  }

  private pick(paneId: number, row: PickerRow): void {
    if (row.kind === "choose") {
      void this.actions.chooseFolder(paneId);
      return;
    }
    const isDefault = row.kind === "default";
    this.actions.arm(paneId, { ws: isDefault ? "" : row.path, isDefault });
  }

  private attach(pane: AppPane, session: SessionRow): void {
    const registry = paneRegistry();
    if (!registry || !session.sessionId) return;
    this.paneSignals.boundBy(pane.id, PaneBoundHow.ATTACH);
    patchPane(this.host, pane.id, {
      unbound: false,
      ws: session.workspacePath || "",
      shape: session.workspaceShape || "flat",
      name: session.name || pane.name,
    });
    void registry.attachExisting(session.sessionId);
  }

  private toggle(path: string): void {
    const { pickerExpandedWs, pickerPagedByWs } = this.host.state;
    const wasOpen = !!pickerExpandedWs[path];
    this.host.setState((state) => ({
      pickerExpandedWs: { ...state.pickerExpandedWs, [path]: !wasOpen },
    }));
    if (wasOpen || pickerPagedByWs[path]) return;
    paneRegistry()
      ?.loadSessionsByWorkspace(path, 0, ROW_SESSIONS)
      .then(({ rows, total }) => {
        this.host.setState((state) => ({
          pickerPagedByWs: { ...state.pickerPagedByWs, [path]: { rows, total } },
        }));
      })
      .catch(() => undefined);
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the method `wsPickerRows`. After the field `modelColumn` add

```tsx
  private readonly workspaceColumn = new WorkspaceColumn(
    this,
    this.pickerActions,
    this.paneSignals,
  );
```

2. `this.wsPickerRows(` becomes `this.workspaceColumn.rows(` in two places (`wsKey`, `pickerView`).
3. Imports: delete `import { stopClick } from "../window/run_initials/stop_click";`; take `SessionRow` and `WorkspaceRow` out of the type import of `"../controller"`, `type WsRowView` out of the import of `"./state/picker"`, and `workspaceRows` and `type RowKind` out of the import of `"../window/run_initials/workspace_rows"`. Before the last of these add `import { WorkspaceColumn } from "../window/run_initials/workspace_column";`.

Settings the move takes with it:

4. `.dependency-cruiser-known-violations.json`: in the object whose `"to"` is `web/window/run_initials/stop_click.ts`, `"to"` becomes `"web/window/run_initials/workspace_column.ts"` and `"unresolvedTo"` becomes `"../window/run_initials/workspace_column"` (card 755 takes it away).
5. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes the size `scripts/check_file_size.py` prints, about 1285.

### Content assertions

- `grep -q "export class WorkspaceColumn" web/window/run_initials/workspace_column.ts`
- `sh -c '! grep -nE "wsPickerRows|loadSessionsByWorkspace" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/run_initials/workspace_column.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/run_initials/workspace_column.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/window/run_initials/__tests__/workspace_rows.spec.ts`

## observation contract

At the close of the pass: the gates `ws_column_opens_down`, `left_folds_workspace`, `model_half_starts_session`, `choose_folder_starts_session` and `attach_existing`.

## done criteria

The workspace column's rows and clicks are in `workspace_column.ts`; `workspace_rows.ts` still works out which rows there are.

## notes

`ROW_SESSIONS` of `workspace_rows.ts` is the five that the old call wrote out. The rows carried `expandKey` and the sessions `row`, which only the old method's own closures read; the closures read them still, and the rows no longer carry them. The records page opens a session in the same way but closes the page in the same change of state; that stays in `App`.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

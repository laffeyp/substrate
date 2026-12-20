# Sprint 753 — the picker's keys

```yaml
---
id: 753
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: `App.wsKey`, 180 lines that answer a key in a pane's picker, leaves `web/app/App.tsx` for the class `PickerKeys` in `web/window/run_initials/picker_keys.ts`, with one method for the control lines, one for the model column and one for the workspace column.

## prerequisites

- 752

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 752 leaves it
- `web/window/run_initials/control_lines.ts`, `picker_actions.ts`, `model_column.ts`, `workspace_column.ts`, `workspace_rows.ts`
- `web/window/tree_keys.ts`, `web/window/app_state.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- Each key does what it does today and prevents its default exactly when it does so today. A key with no meaning on the open line prevents nothing.

## artifact contract

### Files created

`web/window/run_initials/picker_keys.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The keys of a pane's picker. On the GUIDANCE, LENGTH and TONE lines the side arrows move the light,
// Enter picks and Escape goes back a line; in the model column and the workspace column the arrows
// walk the rows and open and fold them.

import {
  PaneDrawnPickerLine,
  PickerFolderDisarmedCause,
  PickerLineEnteredLine,
} from "../../vocabulary/signals.gen";
import { paneOf, patchPane, snapshotOf, type AppHost, type AppPane } from "../app_state";
import { treeKey, type TreeItem } from "../tree_keys";
import {
  GUIDANCE_OPTIONS,
  LENGTH_OPTIONS,
  TONE_OPTIONS,
  type ChoiceOption,
  type SelKey,
} from "./control_lines";
import { litModelRow, type ModelColumn, type ModelColumnRow } from "./model_column";
import type { PickerActions } from "./picker_actions";
import type { WorkspaceColumn, WorkspaceColumnRow } from "./workspace_column";
import { lineStep, tabFill } from "./workspace_rows";

export interface PickerKey {
  key: string;
  shiftKey: boolean;
  altKey: boolean;
  preventDefault(): void;
}

interface ControlLine {
  options: readonly ChoiceOption[];
  selected: SelKey;
  start: number;
  back: PickerLineEnteredLine;
  pick: (at: number) => void;
}

interface TreeRow extends TreeItem {
  toggleExpand: () => void;
  pick: () => void;
}

const LIT_MODEL = '[data-model-half] [data-lit="1"]';
const LIT_WORKSPACE = '[data-ws-lit="1"]';

const opensRow = (event: PickerKey): boolean => event.shiftKey || event.altKey;
const within = (at: number, length: number): number => Math.max(0, Math.min(at, length - 1));
const isOpen = (row: ModelColumnRow): boolean => row.expandable && row.expanded;
const isFolded = (row: ModelColumnRow): boolean => row.expandable && !row.expanded;

function showRow(selector: string): void {
  setTimeout(() => {
    for (const row of document.querySelectorAll(selector)) row.scrollIntoView({ block: "nearest" });
  }, 0);
}

function treeRows(rows: readonly WorkspaceColumnRow[]): TreeRow[] {
  const flat: TreeRow[] = [];
  for (const row of rows) {
    const parent = flat.length;
    const toggleExpand = () => row.toggleExpand();
    flat.push({
      expandable: row.expandable,
      expanded: row.expanded,
      parent: null,
      toggleExpand,
      pick: () => row.pick(),
    });
    for (const session of row.sessions)
      flat.push({
        expandable: false,
        expanded: false,
        parent,
        toggleExpand,
        pick: () => session.pick(),
      });
  }
  return flat;
}

export class PickerKeys {
  private readonly host: AppHost;
  private readonly actions: PickerActions;
  private readonly models: ModelColumn;
  private readonly workspaces: WorkspaceColumn;

  constructor(
    host: AppHost,
    actions: PickerActions,
    models: ModelColumn,
    workspaces: WorkspaceColumn,
  ) {
    this.host = host;
    this.actions = actions;
    this.models = models;
    this.workspaces = workspaces;
  }

  press(paneId: number, event: PickerKey): void {
    const pane = paneOf(this.host.state, paneId);
    if (!pane?.unbound) return;
    const line = pane.armed ? this.controlLine(pane) : null;
    if (line) this.pressControlLine(pane, line, event);
    else if (pane.armed && pane.pickerHalf === PaneDrawnPickerLine.MODEL)
      this.pressModel(pane, event);
    else this.pressWorkspace(pane, event);
  }

  private controlLine(pane: AppPane): ControlLine | null {
    switch (pane.pickerHalf) {
      case PaneDrawnPickerLine.GUIDANCE:
        return {
          options: GUIDANCE_OPTIONS,
          selected: "guidanceSel",
          start: 0,
          back: PickerLineEnteredLine.MODEL,
          pick: (at) => this.actions.pickGuidance(pane.id, GUIDANCE_OPTIONS[at]),
        };
      case PaneDrawnPickerLine.LENGTH:
        return {
          options: LENGTH_OPTIONS,
          selected: "lengthSel",
          start: 1,
          back: PickerLineEnteredLine.GUIDANCE,
          pick: (at) => this.actions.pickLength(pane.id, LENGTH_OPTIONS[at]),
        };
      case PaneDrawnPickerLine.TONE:
        return {
          options: TONE_OPTIONS,
          selected: "toneSel",
          start: 1,
          back: PickerLineEnteredLine.LENGTH,
          pick: (at) => this.actions.pickTone(pane.id, TONE_OPTIONS[at]),
        };
      default:
        return null;
    }
  }

  private pressControlLine(pane: AppPane, line: ControlLine, event: PickerKey): void {
    const step = lineStep(line.options.length, pane[line.selected] ?? line.start, event.key);
    if (!step) return;
    event.preventDefault();
    if ("move" in step) patchPane(this.host, pane.id, { [line.selected]: step.move });
    else if ("pick" in step) line.pick(step.pick);
    else this.actions.goBack(pane.id, line.back);
  }

  private pressModel(pane: AppPane, event: PickerKey): void {
    const { state } = this.host;
    const rows = this.models.rows(pane, snapshotOf(state, state.focused));
    if (!rows.length) return;
    const take = this.modelStep(pane, rows, within(litModelRow(pane, rows), rows.length), event);
    if (!take) return;
    event.preventDefault();
    take();
  }

  private modelStep(
    pane: AppPane,
    rows: ModelColumnRow[],
    at: number,
    event: PickerKey,
  ): (() => void) | null {
    const row = rows[at];
    const toggle = () => {
      this.lightModel(pane.id, at);
      if (row.expandable) row.toggleExpand();
    };
    switch (event.key) {
      case "ArrowDown":
        return () => this.goDownModels(pane.id, rows, at);
      case "ArrowUp":
        return () => this.lightModel(pane.id, (at - 1 + rows.length) % rows.length);
      case "ArrowRight":
        return isFolded(row) ? toggle : null;
      case "ArrowLeft":
        return isOpen(row) ? toggle : () => this.leaveModelRow(pane.id, rows, at);
      case "Enter":
        return opensRow(event) ? toggle : () => this.pickModel(pane.id, rows, at);
      case "Escape":
        return () => this.actions.disarm(pane.id, PickerFolderDisarmedCause.ESCAPE);
      default:
        return null;
    }
  }

  private goDownModels(paneId: number, rows: ModelColumnRow[], at: number): void {
    if (at + 1 >= rows.length) {
      const column = document.querySelector(`[data-pane="${paneId}"] [data-model-scroll]`);
      const scrolls = !!column && column.scrollHeight > column.clientHeight;
      this.lightModel(paneId, scrolls ? at : 0);
      return;
    }
    const next = rows[at + 1];
    const group = rows
      .slice(0, at + 1)
      .reverse()
      .find((row) => row.isGroup);
    if (next.isGroup && !next.expanded && group?.expanded) next.toggleExpand();
    this.lightModel(paneId, at + 1);
  }

  private leaveModelRow(paneId: number, rows: ModelColumnRow[], at: number): void {
    let parent = at - 1;
    while (parent >= 0 && rows[parent].indent >= rows[at].indent) parent--;
    if (parent < 0 || !rows[parent].expanded) {
      this.actions.disarm(paneId, PickerFolderDisarmedCause.ARROW_LEFT);
      return;
    }
    this.lightModel(paneId, parent);
    rows[parent].toggleExpand();
  }

  private pickModel(paneId: number, rows: ModelColumnRow[], at: number): void {
    this.lightModel(paneId, at);
    rows[at].pick();
  }

  private lightModel(paneId: number, at: number): void {
    patchPane(this.host, paneId, { modelSelIdx: at });
    showRow(LIT_MODEL);
  }

  private pressWorkspace(pane: AppPane, event: PickerKey): void {
    const { state } = this.host;
    const recent = snapshotOf(state, state.focused)?.recentWorkspaces ?? [];
    const rows = this.workspaces.rows(pane, recent);
    const flat = treeRows(rows);
    if (!flat.length) return;
    if (event.key === "Tab") {
      this.fillPath(pane.id, rows, event);
      return;
    }
    const step = treeKey(flat, within(pane.wsSelIdx, flat.length), event);
    if (!step) return;
    event.preventDefault();
    if ("move" in step) this.lightWorkspace(pane.id, step.move);
    else if ("toggle" in step) flat[step.toggle].toggleExpand();
    else if ("fold" in step) {
      this.lightWorkspace(pane.id, step.fold);
      flat[step.fold].toggleExpand();
    } else flat[step.pick].pick();
  }

  private fillPath(paneId: number, rows: WorkspaceColumnRow[], event: PickerKey): void {
    const path = tabFill(rows);
    if (path === null) return;
    event.preventDefault();
    patchPane(this.host, paneId, { wsQ: path, wsSelIdx: 0 });
  }

  private lightWorkspace(paneId: number, at: number): void {
    patchPane(this.host, paneId, { wsSelIdx: at });
    showRow(LIT_WORKSPACE);
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the method `wsKey` and the interface `KeyEv`. After the field `workspaceColumn` add

```tsx
  private readonly pickerKeys = new PickerKeys(
    this,
    this.pickerActions,
    this.modelColumn,
    this.workspaceColumn,
  );
```

2. In `onKey`, `this.wsKey(fp.id, e);` becomes `this.pickerKeys.press(fp.id, e);`. In `pickerView`, `onWsKey: (ev?: unknown) => this.wsKey(p.id, ev as KeyEv),` becomes `onWsKey: (ev?: unknown) => this.pickerKeys.press(p.id, ev as PickerKey),`.
3. Imports: delete the import from `"../window/tree_keys"`; the import from `"../window/run_initials/workspace_rows"`, whole, becomes `import { PickerKeys, type PickerKey } from "../window/run_initials/picker_keys";`; take `type ChoiceOption` and `type GuidanceOption` out of the import of `"../window/run_initials/control_lines"` and `PickerLineEnteredLine` out of the import of `"../vocabulary/signals.gen"`.

Settings the move takes with it:

4. `.dependency-cruiser-known-violations.json`: delete the object whose `"to"` is `web/window/tree_keys.ts`; in the object whose `"to"` is `web/window/run_initials/workspace_rows.ts`, `"to"` becomes `"web/window/run_initials/picker_keys.ts"` and `"unresolvedTo"` becomes `"../window/run_initials/picker_keys"` (card 755 takes it away).
5. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes the size `scripts/check_file_size.py` prints, about 1100.

### Content assertions

- `grep -q "export class PickerKeys" web/window/run_initials/picker_keys.ts`
- `sh -c '! grep -nE "wsKey|KeyEv|lineStep|treeKey" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/run_initials/picker_keys.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/run_initials/picker_keys.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/window/run_initials/__tests__/workspace_rows.spec.ts web/window/__tests__/tree_keys.spec.ts`

## observation contract

At the close of the pass: the gates `model_down_drills`, `left_folds_parent`, `left_folds_workspace`, `ws_column_opens_down`, `length_tone_rows`, `ws_input_caret` and `key_signals`.

## done criteria

No method of `App` answers a key of the picker, and each method of `PickerKeys` is within the complexity limit of 10 that `wsKey` broke at 51.

## notes

`treeKey` names `toggle` and `fold` only for a row that opens, so a session in the flat list carries its row's `toggleExpand` without its being called. On Enter with Shift or Option the old code opened the row only when it can open; on the side arrows the row is known to open, so `toggle` serves all three. In `modelStep` the snapshot read is the focused pane's, as it was.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

# Sprint 751 — the picker's model column

```yaml
---
id: 751
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: the rows of the picker's model column with what a click on each does, `App.modelHalfRows`, and the row the light is on, `App.modelSelIdx`, leave `web/app/App.tsx` for `web/window/run_initials/model_column.ts`: the class `ModelColumn` and the function `litModelRow`.

## prerequisites

- 750

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 750 leaves it
- `web/window/run_initials/model_rows.ts`, `web/window/run_initials/picker_actions.ts`, `web/window/top_bar_cards.ts`, `web/window/app_state.ts`
- `web/app/state/picker.ts`

## signal contract

### Emits

none new — behavior-preserving. A picked model still records the model card's closing first.

### Consumes

- the files above

### Invariants

- A pick changes the state, then tells the controller the driver and its version, then, with a folder armed, goes on to the guidance line.

## artifact contract

### Files created

`web/window/run_initials/model_column.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The picker's model column: its rows as the form draws them, what a click on a row or on its arrow
// does, and the row the light is on.

import { paneDriverOf } from "../../app/derive/app_inputs";
import type { ModelRowView } from "../../app/state/picker";
import type { PaneView } from "../../controller";
import { snapshotOf, type AppHost, type AppPane } from "../app_state";
import { paneRegistry } from "../pane_registry";
import type { TopBarCards } from "../top_bar_cards";
import { modelRows, type ModelPick, type ModelRow, type ModelToggle } from "./model_rows";
import type { PickerActions } from "./picker_actions";
import { stopClick } from "./stop_click";

export interface ModelColumnRow extends ModelRowView {
  isGroup: boolean;
  expanded: boolean;
  expandable: boolean;
  current: boolean;
}

export function litModelRow(pane: AppPane, rows: readonly { current: boolean }[]): number {
  if (pane.modelSelIdx !== null) return pane.modelSelIdx;
  return Math.max(
    0,
    rows.findIndex((row) => row.current),
  );
}

export class ModelColumn {
  private readonly host: AppHost;
  private readonly actions: PickerActions;
  private readonly cards: TopBarCards;

  constructor(host: AppHost, actions: PickerActions, cards: TopBarCards) {
    this.host = host;
    this.actions = actions;
    this.cards = cards;
  }

  rows(pane: AppPane, snapshot: PaneView | undefined): ModelColumnRow[] {
    const { state } = this.host;
    return modelRows({
      groups: snapshot?.driverGroups ?? [],
      roster: snapshot?.driverRoster ?? [],
      cliVersions: snapshot?.cliVersions ?? null,
      currentDriver: paneDriverOf(pane, snapshotOf(state, pane.id)),
      expandedGroups: state.driverExpandedGroups,
      expandedCli: state.driverExpandedCli,
      expandedFamily: state.driverExpandedFamily,
    }).map((row) => this.columnRow(pane, row));
  }

  private columnRow(pane: AppPane, row: ModelRow): ModelColumnRow {
    const { pick, toggle } = row;
    return {
      label: row.label,
      indent: row.indent,
      lit: "0",
      cursor: "pointer",
      liveRow: true,
      greyRow: false,
      bg: "transparent",
      color: row.current ? "#e2e5e9" : "#b9bec5",
      isGroup: row.isGroup,
      current: row.current,
      expanded: row.expanded,
      expandable: row.expandable,
      chevron: row.expandable ? (row.expanded ? "▾" : "◂") : " ",
      toggleExpand: toggle ? this.toggling(toggle) : () => undefined,
      pick: "driver" in pick ? () => this.pick(pane, pick) : this.toggling(pick),
    };
  }

  private toggling(what: ModelToggle): (event?: unknown) => void {
    return (event) => {
      stopClick(event);
      this.toggle(what);
    };
  }

  private toggle(what: ModelToggle): void {
    if ("group" in what)
      this.host.setState((state) => ({
        driverExpandedGroups: {
          ...state.driverExpandedGroups,
          [what.group]: !state.driverExpandedGroups[what.group],
        },
      }));
    else if ("cli" in what)
      this.host.setState((state) => ({
        driverExpandedCli: state.driverExpandedCli === what.cli ? null : what.cli,
        driverExpandedFamily: null,
      }));
    else
      this.host.setState((state) => ({
        driverExpandedFamily: state.driverExpandedFamily === what.family ? null : what.family,
      }));
  }

  private pick(pane: AppPane, { driver, version }: ModelPick): void {
    this.cards.noteModelPicked();
    this.host.setState((state) => ({
      ddFor: null,
      driverExpandedCli: null,
      driverExpandedFamily: null,
      panes: state.panes.map((other) => (other.id === pane.id ? { ...other, driver } : other)),
    }));
    const registry = paneRegistry();
    registry?.pickDriver(driver);
    registry?.pickDriverVersion(driver, version);
    if (pane.armed) this.actions.enterGuidance(pane.id);
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the methods `modelHalfRows` and `modelSelIdx`. After the field `pickerActions` add `private readonly modelColumn = new ModelColumn(this, this.pickerActions, this.topBarCards);`.
2. `this.modelHalfRows(` becomes `this.modelColumn.rows(` in two places (`wsKey`, `pickerView`), and `this.modelSelIdx(` becomes `litModelRow(` in two places (`wsKey`, `pickerView`).
3. Imports: the import from `"../window/run_initials/model_rows"`, whole, becomes `import { litModelRow, ModelColumn } from "../window/run_initials/model_column";`; take `paneDriverOf` out of the import of `"./derive/app_inputs"`.

Settings the move takes with it:

4. `.dependency-cruiser-known-violations.json`: in the object whose `"to"` is `web/window/run_initials/model_rows.ts`, `"to"` becomes `"web/window/run_initials/model_column.ts"` and `"unresolvedTo"` becomes `"../window/run_initials/model_column"`.
5. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes the size `scripts/check_file_size.py` prints, about 1370.

### Content assertions

- `grep -q "export class ModelColumn" web/window/run_initials/model_column.ts`
- `sh -c '! grep -nE "modelHalfRows|this\.modelSelIdx|pickDriver" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/run_initials/model_column.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/run_initials/model_column.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/window/run_initials/__tests__/model_rows.spec.ts`

## observation contract

At the close of the pass: the gates `model_half_starts_session`, `model_down_drills`, `left_folds_parent`, `cli_version_picker` and `no_default_model`.

## done criteria

The model column's rows and clicks are in `model_column.ts`; `model_rows.ts` still works out which rows there are.

## notes

The rows carried a field `notHeader`, always true, which nothing reads (`git grep notHeader` finds only `App.tsx`); it is left out. `paneDriverOf` is given the pane's own snapshot and `modelRows` the focused pane's, as before.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

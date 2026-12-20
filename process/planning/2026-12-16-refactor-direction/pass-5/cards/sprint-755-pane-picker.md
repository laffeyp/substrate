# Sprint 755 — the picker behind one name

```yaml
---
id: 755
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: the four parts of the picker that `App` now holds side by side, its actions, its two columns and its keys, are held by one class, `PanePicker` in `web/window/run_initials/pane_picker.ts`. `App` asks it for three things: every unbound pane's view, the answer to a key, and the folder dialog (rule 11).

## prerequisites

- 754

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `web/app/App.tsx`, as card 754 leaves it
- `web/window/run_initials/picker_actions.ts`, `model_column.ts`, `workspace_column.ts`, `picker_keys.ts`, `picker_view.ts`
- `web/window/app_state.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- Every unbound pane's rows are worked out from the focused pane's snapshot, as before.

## artifact contract

### Files created

`web/window/run_initials/pane_picker.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The picker of the window's unbound panes: what each shows, what a key in it does, and the folder
// dialog. It is put together here from its actions, its two columns and its keys.

import type { PickerView } from "../../app/state/picker";
import { focusedPane, snapshotOf, type AppHost } from "../app_state";
import type { PaneSignals } from "../pane_signals";
import type { TopBarCards } from "../top_bar_cards";
import { ModelColumn } from "./model_column";
import { PickerActions } from "./picker_actions";
import { PickerKeys, type PickerKey } from "./picker_keys";
import { pickerView } from "./picker_view";
import { WorkspaceColumn } from "./workspace_column";

export class PanePicker {
  private readonly host: AppHost;
  private readonly actions: PickerActions;
  private readonly models: ModelColumn;
  private readonly workspaces: WorkspaceColumn;
  private readonly keys: PickerKeys;

  constructor(host: AppHost, paneSignals: PaneSignals, cards: TopBarCards) {
    this.host = host;
    this.actions = new PickerActions(host, paneSignals);
    this.models = new ModelColumn(host, this.actions, cards);
    this.workspaces = new WorkspaceColumn(host, this.actions, paneSignals);
    this.keys = new PickerKeys(host, this.actions, this.models, this.workspaces);
  }

  views(): Record<number, PickerView> {
    const { state } = this.host;
    const snapshot = snapshotOf(state, focusedPane(state).id);
    const paneWidth = state.winW / state.cols;
    return Object.fromEntries(
      state.panes
        .filter((pane) => pane.unbound)
        .map((pane) => [
          pane.id,
          pickerView(pane, {
            workspaceRows: this.workspaces.rows(pane, snapshot?.recentWorkspaces ?? []),
            modelRows: this.models.rows(pane, snapshot),
            paneWidth,
            actions: this.actions,
            onKey: (event) => this.keys.press(pane.id, event),
          }),
        ]),
    );
  }

  press(paneId: number, event: PickerKey): void {
    this.keys.press(paneId, event);
  }

  chooseFolder(paneId: number): Promise<void> {
    return this.actions.chooseFolder(paneId);
  }
}
```

### Files modified

`web/app/App.tsx`:

1. The fields `pickerActions`, `modelColumn`, `workspaceColumn` and `pickerKeys` become one, in their place: `private readonly panePicker = new PanePicker(this, this.paneSignals, this.topBarCards);`.
2. In `computeViews` the statement `this.pickerViews = Object.fromEntries( ... );`, whole, becomes `this.pickerViews = this.panePicker.views();`, and the line `const paneW = state.winW / state.cols;` is deleted.
3. In `openKey`, `this.pickerActions.chooseFolder(` becomes `this.panePicker.chooseFolder(`. In `onKey`, `this.pickerKeys.press(` becomes `this.panePicker.press(`.
4. Imports: the imports from `"../window/run_initials/model_column"`, `"../window/run_initials/picker_actions"`, `"../window/run_initials/picker_keys"`, `"../window/run_initials/picker_view"` and `"../window/run_initials/workspace_column"` become one: `import { PanePicker } from "../window/run_initials/pane_picker";`.

Settings the move takes with it:

5. `.dependency-cruiser-known-violations.json`: delete the objects whose `"to"` is `web/window/run_initials/model_column.ts`, `web/window/run_initials/picker_keys.ts`, `web/window/run_initials/picker_view.ts` and `web/window/run_initials/workspace_column.ts`; in the object whose `"to"` is `web/window/run_initials/picker_actions.ts`, `"to"` becomes `"web/window/run_initials/pane_picker.ts"` and `"unresolvedTo"` becomes `"../window/run_initials/pane_picker"`.
6. `scripts/baselines/entries/window-app.json`: if `scripts/check_file_size.py` says the value of `"substrate-ui/web/app/App.tsx"` is too high, it becomes the size it prints, about 895.

### Content assertions

- `grep -q "export class PanePicker" web/window/run_initials/pane_picker.ts`
- `sh -c 'test $(grep -c "run_initials/" web/app/App.tsx) -eq 1'`
- `sh -c 'test $(grep -c "\"to\": \"web/window/run_initials/" .dependency-cruiser-known-violations.json) -eq 1'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/run_initials/pane_picker.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/run_initials/pane_picker.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `sh -c 'npx tsx --test web/window/run_initials/__tests__/*.spec.ts'`

## observation contract

At the close of the pass: the gates of cards 748 to 754.

## done criteria

`App` names one module of `run_initials/`.

## notes

none

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

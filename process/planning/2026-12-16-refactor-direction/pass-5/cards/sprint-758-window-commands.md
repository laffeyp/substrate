# Sprint 758 — the menu's commands

```yaml
---
id: 758
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: the chain of 14 tests by which `App.componentDidMount` carries out a command of the menu, and `App.openKey`, leave `web/app/App.tsx` for the class `WindowCommands` in `web/window/window_commands.ts`, as a table with one entry for each command (rule 13, Strategy).

## prerequisites

- 757

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 757 leaves it
- `web/surface/menu_commands.ts`, `electron/menu_commands.ts`
- `web/editor/editor_layout.ts`, `web/editor/tabs.ts`, `web/editor/focused_group.ts`
- `web/window/view_changes.ts`, `web/window/pane_grid.ts`, `web/window/run_initials/pane_picker.ts`

## signal contract

### Emits

none new — behavior-preserving. `UNDO_ROUTED` and `EDITOR_KEY_REFUSED` keep their moments and payloads.

### Consumes

- the files above

### Invariants

- Every command of `ShellCommand` has an entry; the compiler fails if one is missing.
- The four commands of the editor's layout do nothing outside the editor.

## artifact contract

### Files created

`web/window/window_commands.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// What each command of the menu does in this window. Close, save, undo and redo act on the editor
// while it is the open view, and on the page otherwise.

import { toggleDock, toggleFocus, toggleSwap } from "../editor/editor_layout";
import { editorFor } from "../editor/editor_pane_state";
import { requestSave, routeUndo } from "../editor/focused_group";
import { openQuick } from "../editor/QuickOpen";
import { closeFile, closeFocusedGroup } from "../editor/tabs";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import type { ShellCommand } from "../surface/menu_commands";
import {
  EditorGroupClosedHow,
  EditorKeyRefusedReason,
  RecordOpenedHow,
  Signal,
  UndoRoutedDirection,
  UndoRoutedTo,
  ViewChangedCause,
} from "../vocabulary/signals.gen";
import { showsPicker, type AppHost } from "./app_state";
import { openSettings } from "./dialog_state";
import { Surface } from "./open_view";
import type { PaneGrid } from "./pane_grid";
import { controllerOf } from "./pane_registry";
import type { PanePicker } from "./run_initials/pane_picker";
import type { ViewChanges } from "./view_changes";

export interface CommandParts {
  viewChanges: ViewChanges;
  paneGrid: PaneGrid;
  panePicker: PanePicker;
}

function refuseKey(key: string, reason: EditorKeyRefusedReason, paneId: number): void {
  emitSignal(Signal.EDITOR_KEY_REFUSED, { key, reason }, { pane_id: paneId });
}

function undoOnPage(direction: "undo" | "redo"): UndoRoutedTo {
  return document.execCommand(direction) ? UndoRoutedTo.PAGE : UndoRoutedTo.NONE;
}

function closeInEditor(paneId: number): void {
  const { active } = editorFor(paneId).getSnapshot();
  if (active) closeFile(active, paneId);
  else if (!closeFocusedGroup(paneId, EditorGroupClosedHow.KEY))
    refuseKey("Meta+w", EditorKeyRefusedReason.NO_FILE, paneId);
}

function chooseRecord(): void {
  const native = (
    window as unknown as { native?: { openRecordDialog?: () => Promise<string | null> } }
  ).native;
  native
    ?.openRecordDialog?.()
    .then((path) => {
      if (!path) return;
      controllerOf(1)
        ?.attach.attachRecordRoot(path, RecordOpenedHow.OPEN_RECORD)
        .catch(() => undefined);
    })
    .catch(() => undefined);
}

export class WindowCommands {
  private readonly host: AppHost;
  private readonly parts: CommandParts;
  private readonly actions: Record<ShellCommand, () => void> = {
    "toggle-meta": () => this.parts.viewChanges.toggleMeta(ViewChangedCause.MENU),
    "toggle-assays": () =>
      this.parts.viewChanges.togglePage(Surface.Assay, ViewChangedCause.MENU),
    "toggle-editor": () =>
      this.parts.viewChanges.toggleEditor(ViewChangedCause.MENU, "View > Editor"),
    "leave-editor": () =>
      this.inEditor(() => this.parts.viewChanges.show("panes", ViewChangedCause.KEY)),
    "editor-dock": () => this.inEditor(toggleDock),
    "editor-swap": () => this.inEditor(toggleSwap),
    "editor-focus": () => this.inEditor(toggleFocus),
    "quick-open": () => this.inEditor(openQuick),
    settings: openSettings,
    "close-pane": () => this.inEditor(closeInEditor, (paneId) => this.parts.paneGrid.close(paneId)),
    save: () =>
      this.inEditor(requestSave, (paneId) =>
        refuseKey("Meta+s", EditorKeyRefusedReason.NOT_EDITOR, paneId),
      ),
    undo: () => this.stepHistory("undo", UndoRoutedDirection.UNDO),
    redo: () => this.stepHistory("redo", UndoRoutedDirection.REDO),
    open: () => this.open(),
  };

  constructor(host: AppHost, parts: CommandParts) {
    this.host = host;
    this.parts = parts;
  }

  run(command: ShellCommand): void {
    this.actions[command]();
  }

  private inEditor(
    action: (paneId: number) => void,
    otherwise?: (paneId: number) => void,
  ): void {
    const { vs, focused } = this.host.state;
    if (vs.view === "editor") action(focused);
    else otherwise?.(focused);
  }

  private stepHistory(command: "undo" | "redo", direction: UndoRoutedDirection): void {
    const { vs, focused } = this.host.state;
    const target = vs.view === "editor" ? routeUndo(command) : undoOnPage(command);
    emitSignal(Signal.UNDO_ROUTED, { direction, to: target }, { pane_id: focused });
  }

  private open(): void {
    const { state } = this.host;
    if (showsPicker(state, state.focused) && state.vs.view === "panes")
      void this.parts.panePicker.chooseFolder(state.focused);
    else chooseRecord();
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the method `openKey`. After the field `paneSnapshots` add

```tsx
  private readonly commands = new WindowCommands(this, {
    viewChanges: this.viewChanges,
    paneGrid: this.paneGrid,
    panePicker: this.panePicker,
  });
```

2. In `componentDidMount` the statement `this.offs.push( onCommand((command) => { ... }), );`, whole, becomes `this.offs.push(onCommand((command) => this.commands.run(command)));`.
3. Imports: take `toggleDock`, `toggleFocus` and `toggleSwap` out of the import of `"../editor/editor_layout"`; take `closeFile` and `closeFocusedGroup` out of the import of `"../editor/tabs"`; delete the import from `"../editor/focused_group"`; take `EditorGroupClosedHow`, `EditorKeyRefusedReason`, `RecordOpenedHow`, `UndoRoutedDirection` and `UndoRoutedTo` out of the import of `"../vocabulary/signals.gen"`. After the import of `ViewChanges` add `import { WindowCommands } from "../window/window_commands";`.

Settings the move takes with it:

4. `.dependency-cruiser-known-violations.json`: add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/window_commands.ts",
    "unresolvedTo": "../window/window_commands",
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

5. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes the size `scripts/check_file_size.py` prints, about 545.

### Content assertions

- `grep -q "export class WindowCommands" web/window/window_commands.ts`
- `sh -c '! grep -nE "openKey|execCommand|command ===" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/window_commands.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/window_commands.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent signals`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

No spec covers the commands.

## observation contract

At the close of the pass: the gates `menu_commands`, `editor_undo`, `editor_save`, `editor_find_and_close`, `editor_layout`, `editor_quick_open`, `editor_groups`, `view_signals`, `choose_folder_starts_session` and the flow `electron_menu`.

## done criteria

A command of the menu is carried out by its entry in one table.

## notes

`menu-commands` is the closed list of the words (`electron/menu_commands.ts`), and `leave-editor` is the one the window sends itself.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

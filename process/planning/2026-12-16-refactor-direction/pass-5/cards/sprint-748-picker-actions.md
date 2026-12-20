# Sprint 748 — what a pick in the picker does

```yaml
---
id: 748
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: the steps by which an unbound pane gets its folder, model, guidance, length and tone, and is bound, leave `web/app/App.tsx` for the class `PickerActions` in `web/window/run_initials/picker_actions.ts`. With them go the signals `PICKER_FOLDER_ARMED`, `PICKER_FOLDER_DISARMED`, `PICKER_LINE_ENTERED` and `PICKER_COMMITTED`.

## prerequisites

- 747

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 747 leaves it
- `web/window/app_state.ts`, `web/window/pane_signals.ts`, `web/window/pane_registry.ts`
- `web/window/run_initials/control_lines.ts`, `web/window/run_initials/workspace_rows.ts`

## signal contract

### Emits

none new — behavior-preserving. The four tags keep their moments, their payloads and their place before the change of state.

### Consumes

- the files above

### Invariants

- A pick on a line does nothing unless a folder is armed and that line is the open one.
- The pane is bound only if it is still unbound when the change is applied.

## artifact contract

### Files created

`web/window/run_initials/picker_actions.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// What a pick in a pane's picker does: arms a folder, goes from line to line and back, and, once the
// tone is picked, binds the pane and hands its folder and settings to the controller.

import { emit as emitSignal } from "../../instrumentation/signal_emitter";
import {
  PaneBoundHow,
  PaneDrawnPickerLine,
  PickerFolderArmedSource,
  PickerFolderDisarmedCause,
  PickerLineEnteredCause,
  PickerLineEnteredLine,
  Signal,
} from "../../vocabulary/signals.gen";
import { paneOf, patchPane, type AppHost, type Armed } from "../app_state";
import { paneRegistry } from "../pane_registry";
import type { PaneSignals } from "../pane_signals";
import {
  GUIDANCE_OPTIONS,
  LENGTH_DEFAULT_AT,
  TONE_DEFAULT_AT,
  type GuidanceOption,
  type ValueOption,
} from "./control_lines";
import { paneShape, SHARED_SANDBOX } from "./workspace_rows";

const DRAWN_LINE: Record<PickerLineEnteredLine, PaneDrawnPickerLine> = {
  [PickerLineEnteredLine.MODEL]: PaneDrawnPickerLine.MODEL,
  [PickerLineEnteredLine.GUIDANCE]: PaneDrawnPickerLine.GUIDANCE,
  [PickerLineEnteredLine.LENGTH]: PaneDrawnPickerLine.LENGTH,
  [PickerLineEnteredLine.TONE]: PaneDrawnPickerLine.TONE,
};

function noteDisarmed(paneId: number, cause: PickerFolderDisarmedCause): void {
  emitSignal(Signal.PICKER_FOLDER_DISARMED, { pane_id: paneId, cause }, { pane_id: paneId });
}

function noteLine(
  paneId: number,
  line: PickerLineEnteredLine,
  cause: PickerLineEnteredCause,
): void {
  emitSignal(Signal.PICKER_LINE_ENTERED, { pane_id: paneId, line, cause }, { pane_id: paneId });
}

export class PickerActions {
  private readonly host: AppHost;
  private readonly paneSignals: PaneSignals;

  constructor(host: AppHost, paneSignals: PaneSignals) {
    this.host = host;
    this.paneSignals = paneSignals;
  }

  arm(paneId: number, folder: Armed, source = PickerFolderArmedSource.ROW): void {
    emitSignal(
      Signal.PICKER_FOLDER_ARMED,
      { pane_id: paneId, workspace: folder.ws || null, is_default: folder.isDefault, source },
      { pane_id: paneId },
    );
    patchPane(this.host, paneId, {
      armed: folder,
      pickerHalf: PaneDrawnPickerLine.MODEL,
      modelSelIdx: null,
    });
  }

  async chooseFolder(paneId: number): Promise<void> {
    const native = (window as unknown as { native?: { pickFolder?: () => Promise<string | null> } })
      .native;
    if (!native?.pickFolder) {
      document.querySelector<HTMLElement>(`[data-ws-input="${paneId}"]`)?.focus();
      return;
    }
    const path = await native.pickFolder().catch(() => null);
    if (!path) return;
    await paneRegistry()
      ?.addWorkspace(path)
      .catch(() => undefined);
    this.arm(paneId, { ws: path, isDefault: false }, PickerFolderArmedSource.DIALOG);
  }

  disarm(paneId: number, cause: PickerFolderDisarmedCause): void {
    noteDisarmed(paneId, cause);
    patchPane(this.host, paneId, {
      armed: null,
      pickerHalf: PaneDrawnPickerLine.WS,
      modelSelIdx: null,
    });
  }

  typePath(paneId: number, typed: string): void {
    if (paneOf(this.host.state, paneId)?.armed)
      noteDisarmed(paneId, PickerFolderDisarmedCause.TYPED);
    patchPane(this.host, paneId, {
      wsQ: typed,
      wsSelIdx: 0,
      armed: null,
      pickerHalf: PaneDrawnPickerLine.WS,
      modelSelIdx: null,
    });
  }

  enterGuidance(paneId: number): void {
    noteLine(paneId, PickerLineEnteredLine.GUIDANCE, PickerLineEnteredCause.PICKED);
    this.host.setState((state) => ({
      panes: state.panes.map((pane) => {
        if (pane.id !== paneId) return pane;
        const level = pane.guidance ?? null;
        const at = GUIDANCE_OPTIONS.findIndex((option) => option.level === level);
        return {
          ...pane,
          pickerHalf: PaneDrawnPickerLine.GUIDANCE,
          guidanceSel: Math.max(0, at),
        };
      }),
    }));
  }

  pickGuidance(paneId: number, option: GuidanceOption): void {
    if (!this.isOpen(paneId, PaneDrawnPickerLine.GUIDANCE)) return;
    noteLine(paneId, PickerLineEnteredLine.LENGTH, PickerLineEnteredCause.PICKED);
    patchPane(this.host, paneId, {
      guidance: option.level,
      pickerHalf: PaneDrawnPickerLine.LENGTH,
      lengthSel: LENGTH_DEFAULT_AT,
    });
    paneRegistry()?.pickBundle(option.bundle);
  }

  pickLength(paneId: number, option: ValueOption): void {
    if (!this.isOpen(paneId, PaneDrawnPickerLine.LENGTH)) return;
    noteLine(paneId, PickerLineEnteredLine.TONE, PickerLineEnteredCause.PICKED);
    patchPane(this.host, paneId, {
      length: option.value,
      pickerHalf: PaneDrawnPickerLine.TONE,
      toneSel: TONE_DEFAULT_AT,
    });
  }

  pickTone(paneId: number, option: ValueOption): void {
    const pane = paneOf(this.host.state, paneId);
    if (!pane?.armed || pane.pickerHalf !== PaneDrawnPickerLine.TONE) return;
    patchPane(this.host, paneId, { tone: option.value });
    paneRegistry()?.pickControls(pane.length || null, option.value);
    this.commit(paneId, pane.armed);
  }

  goBack(paneId: number, line: PickerLineEnteredLine): void {
    noteLine(paneId, line, PickerLineEnteredCause.BACK);
    patchPane(this.host, paneId, { pickerHalf: DRAWN_LINE[line] });
  }

  private isOpen(paneId: number, line: PaneDrawnPickerLine): boolean {
    const pane = paneOf(this.host.state, paneId);
    return !!pane?.armed && pane.pickerHalf === line;
  }

  private commit(paneId: number, folder: Armed): void {
    emitSignal(
      Signal.PICKER_COMMITTED,
      { pane_id: paneId, workspace: folder.ws || null, is_default: folder.isDefault },
      { pane_id: paneId },
    );
    this.paneSignals.boundBy(paneId, PaneBoundHow.PICKER);
    const registry = paneRegistry();
    registry?.pickWorkspace(folder.isDefault ? null : folder.ws);
    if (!folder.isDefault && folder.ws !== SHARED_SANDBOX) void registry?.addWorkspace(folder.ws);
    this.bind(paneId, folder);
  }

  private bind(paneId: number, folder: Armed): void {
    this.host.setState((state) => {
      if (!paneOf(state, paneId)?.unbound) return null;
      const bound = {
        unbound: false,
        ws: folder.isDefault ? "" : folder.ws,
        shape: paneShape(folder.ws, folder.isDefault),
      };
      return {
        panes: state.panes.map((pane) => (pane.id === paneId ? { ...pane, ...bound } : pane)),
      };
    });
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the methods `bindPane`, `armWorkspace`, `pickFolder`, `disarmWorkspace`, `enterGuidance`, `pickGuidance`, `pickLength`, `pickTone` and `commitPane`, and the constant `HALF_OF_LINE`. After the field `topBarControls` add `private readonly pickerActions = new PickerActions(this, this.paneSignals);`.
2. Replace, everywhere:

| Old text | New text |
| --- | --- |
| `this.pickFolder(` (2 places: `openKey`, `wsPickerRows`) | `this.pickerActions.chooseFolder(` |
| `this.disarmWorkspace(` (3 places) | `this.pickerActions.disarm(` |
| `this.enterGuidance(` | `this.pickerActions.enterGuidance(` |
| `this.pickGuidance(` (2 places) | `this.pickerActions.pickGuidance(` |
| `this.pickLength(` (2 places) | `this.pickerActions.pickLength(` |
| `this.pickTone(` (2 places) | `this.pickerActions.pickTone(` |

3. In `wsPickerRows`, `this.armWorkspace(p.id, row.kind === "default" ? "" : row.path, row.kind === "default");` becomes

```tsx
        const isDefault = row.kind === "default";
        this.pickerActions.arm(p.id, { ws: isDefault ? "" : row.path, isDefault });
```

4. In `wsKey` the lines

```tsx
        emitSignal(
          Signal.PICKER_LINE_ENTERED,
          { pane_id: paneId, line: back, cause: PickerLineEnteredCause.BACK },
          { pane_id: paneId },
        );
        patchPane(this, paneId, { pickerHalf: HALF_OF_LINE[back] });
```

become `        this.pickerActions.goBack(paneId, back);`.

5. In `pickerView` the member `onWsQ`, whole, becomes `onWsQ: (ev) => this.pickerActions.typePath(p.id, ev.target.value),`.
6. Imports: take `type Armed` out of the import of `"../window/app_state"`, `paneShape` and `SHARED_SANDBOX` out of the import of `"../window/run_initials/workspace_rows"`, and `PickerFolderArmedSource` and `PickerLineEnteredCause` out of the import of `"../vocabulary/signals.gen"`. Before the import from `"../window/run_initials/workspace_rows"` add `import { PickerActions } from "../window/run_initials/picker_actions";`.

Settings the move takes with it:

7. `.dependency-cruiser-known-violations.json`: add, last in the list (card 755 takes it away):

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/run_initials/picker_actions.ts",
    "unresolvedTo": "../window/run_initials/picker_actions",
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

8. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes the size `scripts/check_file_size.py` prints, about 1450.

### Content assertions

- `grep -q "export class PickerActions" web/window/run_initials/picker_actions.ts`
- `sh -c '! grep -nE "Signal.PICKER_|armWorkspace|commitPane|bindPane|HALF_OF_LINE" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/run_initials/picker_actions.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/run_initials/picker_actions.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent signals`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/window/run_initials/__tests__/workspace_rows.spec.ts`

## observation contract

At the close of the pass: the gates `choose_folder_starts_session`, `model_half_starts_session`, `length_tone_rows`, `ws_column_opens_down`, `ws_input_caret` and `pane_signals`.

## done criteria

`App` writes no `PICKER_` signal, and every step of the picker is a method of `PickerActions`.

## notes

`findIndex` gives -1 or a place, so `Math.max(0, at)` is the old `at < 0 ? 0 : at`. The folder is passed as `Armed`, the type the pane keeps it in, where the old methods took its two fields side by side, one of them a positional boolean (rule 14).

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

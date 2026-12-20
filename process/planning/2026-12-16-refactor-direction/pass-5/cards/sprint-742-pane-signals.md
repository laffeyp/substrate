# Sprint 742 — the record of the panes

```yaml
---
id: 742
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: the writing of what happens to the panes leaves `web/app/App.tsx` for the class `PaneSignals` in `web/window/pane_signals.ts`: `PANE_OPENED`, `PANE_CLOSED`, `PANE_BOUND`, `PANE_FOCUSED` and `PANE_DRAWN`, with the four fields that serve nothing else (`focusCause`, `bindHow`, `startPanes`, `lastDrawn`).

## prerequisites

- 741

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `web/app/App.tsx`, as card 741 leaves it
- `web/window/app_state.ts`, `web/app/derive/app_inputs.ts`, `web/app/state/picker.ts`
- `web/views/session_bar_line.ts`

## signal contract

### Emits

none new — behavior-preserving. The five tags keep their order, their payloads and the order of each payload's fields.

### Consumes

- the files above

### Invariants

- In one commit: first each closed pane in its old order, then each pane's opening and binding in the new order, then the focus.
- `PANE_DRAWN` is written only when its payload differs from the pane's last.
- A closed pane's editor state is dropped right after `PANE_CLOSED`.

## artifact contract

### Files created

`web/window/pane_signals.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The trace's record of the panes: which opened, closed, took a session or the focus, and what each
// one draws. What opens, binds or focuses a pane names the cause first; the record is written after
// the commit, from the state before it and the state after.

import { paneDriverOf } from "../app/derive/app_inputs";
import type { PickerView } from "../app/state/picker";
import type { PaneView } from "../controller";
import { dropEditor } from "../editor/editor_pane_state";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { liveActivity, type Activity } from "../views/session_bar_line";
import {
  PaneBoundBinding,
  PaneBoundHow,
  PaneDrawnConnection,
  PaneDrawnState,
  PaneDrawnTurnState,
  PaneFocusedCause,
  PaneOpenedCause,
  Signal,
  type SignalPayloads,
} from "../vocabulary/signals.gen";
import { showsBinding, snapshotOf, type AppPane, type AppState } from "./app_state";

type PaneDrawn = SignalPayloads[Signal.PANE_DRAWN];

const TURN_OF_ACTIVITY: Record<Activity["kind"], PaneDrawnTurnState> = {
  live: PaneDrawnTurnState.RUNNING,
  failed: PaneDrawnTurnState.FAILED,
  recap: PaneDrawnTurnState.PARKED,
};

function drawnTurn(snapshot: PaneView | undefined): PaneDrawnTurnState {
  const activity = liveActivity(snapshot);
  if (!activity) return PaneDrawnTurnState.IDLE;
  const turn = TURN_OF_ACTIVITY[activity.kind];
  return turn === PaneDrawnTurnState.PARKED && snapshot?.endedReason
    ? PaneDrawnTurnState.ENDED
    : turn;
}

function drawnSession(pane: AppPane, snapshot: PaneView | undefined): PaneDrawn {
  return {
    pane_id: pane.id,
    state: pane.runRoot ? PaneDrawnState.RECORD : PaneDrawnState.SESSION,
    connection: snapshot?.connection ?? PaneDrawnConnection.IDLE,
    turn_state: drawnTurn(snapshot),
    driver_shown: paneDriverOf(pane, snapshot),
    named: !!snapshot?.sessionName,
    ...(snapshot?.sessionId ? { session_id: snapshot.sessionId } : {}),
  };
}

function drawnPicker(
  pane: AppPane,
  snapshot: PaneView | undefined,
  view: PickerView | undefined,
): PaneDrawn {
  return {
    pane_id: pane.id,
    state: PaneDrawnState.PICKER,
    picker_line: pane.pickerHalf,
    armed: !!pane.armed,
    folder_rows: view ? view.wsRows.length : 0,
    model_rows: view ? view.modelRows.length : 0,
    driver_shown: paneDriverOf(pane, snapshot),
  };
}

export class PaneSignals {
  private focusCause: PaneFocusedCause | null = null;
  private readonly boundHow = new Map<number, PaneBoundHow>();
  private readonly openedAtStart = new Set<number>();
  private readonly lastDrawn = new Map<number, string>();

  boundBy(paneId: number, how: PaneBoundHow): void {
    this.boundHow.set(paneId, how);
  }

  focusedBy(cause: PaneFocusedCause): void {
    this.focusCause = cause;
  }

  opensAtStart(paneId: number): void {
    this.openedAtStart.add(paneId);
  }

  noteStart(panes: readonly AppPane[]): void {
    for (const pane of panes) {
      if (pane.id === 1) continue;
      emitSignal(
        Signal.PANE_OPENED,
        { pane_id: pane.id, cause: PaneOpenedCause.START },
        { pane_id: pane.id },
      );
    }
  }

  noteChanges(before: AppState, now: AppState): void {
    const beforeIds = new Set(before.panes.map((pane) => pane.id));
    const nowIds = new Set(now.panes.map((pane) => pane.id));
    for (const pane of before.panes) if (!nowIds.has(pane.id)) this.noteClosed(pane, before);
    for (const pane of now.panes) {
      const earlier = before.panes.find((other) => other.id === pane.id);
      if (!earlier) this.noteOpened(pane);
      const wasBound = !!earlier && showsBinding(earlier, before.controllerSnapshots);
      if (!wasBound && showsBinding(pane, now.controllerSnapshots)) this.noteBound(pane, now);
    }
    this.noteFocus(before, now, beforeIds, nowIds);
    this.focusCause = null;
  }

  noteDrawn(state: AppState, pickerViews: Readonly<Record<number, PickerView>>): void {
    for (const pane of state.panes) {
      const snapshot = snapshotOf(state, pane.id);
      const drawn = showsBinding(pane, state.controllerSnapshots)
        ? drawnSession(pane, snapshot)
        : drawnPicker(pane, snapshot, pickerViews[pane.id]);
      const key = JSON.stringify(drawn);
      if (this.lastDrawn.get(pane.id) === key) continue;
      this.lastDrawn.set(pane.id, key);
      emitSignal(Signal.PANE_DRAWN, drawn, { pane_id: pane.id });
    }
    const shown = new Set(state.panes.map((pane) => pane.id));
    for (const paneId of [...this.lastDrawn.keys()])
      if (!shown.has(paneId)) this.lastDrawn.delete(paneId);
  }

  private noteClosed(pane: AppPane, before: AppState): void {
    emitSignal(
      Signal.PANE_CLOSED,
      { pane_id: pane.id, had_session: showsBinding(pane, before.controllerSnapshots) },
      { pane_id: pane.id },
    );
    dropEditor(pane.id);
    this.boundHow.delete(pane.id);
  }

  private noteOpened(pane: AppPane): void {
    const cause = this.openedAtStart.delete(pane.id)
      ? PaneOpenedCause.START
      : pane.runRoot
        ? PaneOpenedCause.RUN
        : pane.childSid
          ? PaneOpenedCause.DELEGATE
          : PaneOpenedCause.SPLIT;
    emitSignal(Signal.PANE_OPENED, { pane_id: pane.id, cause }, { pane_id: pane.id });
  }

  private noteBound(pane: AppPane, now: AppState): void {
    const named = this.boundHow.get(pane.id);
    this.boundHow.delete(pane.id);
    const how = pane.runRoot
      ? PaneBoundHow.RUN
      : pane.childSid
        ? PaneBoundHow.CHILD
        : (named ?? PaneBoundHow.DIRECT);
    const sessionId = pane.childSid || snapshotOf(now, pane.id)?.sessionId;
    emitSignal(
      Signal.PANE_BOUND,
      {
        pane_id: pane.id,
        binding: pane.runRoot ? PaneBoundBinding.RECORD : PaneBoundBinding.SESSION,
        how,
        ...(sessionId ? { session_id: sessionId } : {}),
      },
      { pane_id: pane.id },
    );
  }

  private noteFocus(
    before: AppState,
    now: AppState,
    beforeIds: ReadonlySet<number>,
    nowIds: ReadonlySet<number>,
  ): void {
    if (now.focused === before.focused) return;
    const cause = !beforeIds.has(now.focused)
      ? PaneFocusedCause.SPLIT
      : !nowIds.has(before.focused)
        ? PaneFocusedCause.CLOSE
        : this.focusCause;
    if (cause)
      emitSignal(Signal.PANE_FOCUSED, { pane_id: now.focused, cause }, { pane_id: now.focused });
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the fields `focusCause`, `bindHow`, `startPanes` and `lastDrawn`. Before the field `viewChanges` add `private readonly paneSignals = new PaneSignals();`.
2. Delete the methods `notePanes` and `notePaneDrawn` and the constant `TURN_OF_ACTIVITY`.
3. In `componentDidMount` the loop `for (const p of this.state.panes) if (p.id !== 1) emitSignal(Signal.PANE_OPENED, …);`, its first seven lines, becomes `this.paneSignals.noteStart(this.state.panes);`.
4. Replace, everywhere:

| Old text | New text |
| --- | --- |
| `this.bindHow.set(` | `this.paneSignals.boundBy(` |
| `this.focusCause = PaneFocusedCause.OPEN;` (4 places) | `this.paneSignals.focusedBy(PaneFocusedCause.OPEN);` |
| `this.focusCause = PaneFocusedCause.CLICK;` | `this.paneSignals.focusedBy(PaneFocusedCause.CLICK);` |
| `this.startPanes.add(` | `this.paneSignals.opensAtStart(` |
| `this.notePanes(prevState);` | `this.paneSignals.noteChanges(prevState, this.state);` |
| `this.notePaneDrawn();` (2 places) | `this.paneSignals.noteDrawn(this.state, this.pickerViews);` |

5. Imports: delete `import { liveActivity } from "../views/session_bar_line";` and `import type { Activity } from "../views/session_bar_line";`; take `dropEditor` out of the import of `"../editor/editor_pane_state"`, `showsBinding` out of the import of `"../window/app_state"`, and `PaneBoundBinding`, `PaneDrawnState`, `PaneDrawnTurnState` and `PaneOpenedCause` out of the import of `"../vocabulary/signals.gen"`. Before the import of `ViewChanges` add `import { PaneSignals } from "../window/pane_signals";`.

Settings the move takes with it:

6. `.dependency-cruiser-known-violations.json`: add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/pane_signals.ts",
    "unresolvedTo": "../window/pane_signals",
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

7. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes the size `scripts/check_file_size.py` prints, about 1910.

### Content assertions

- `grep -q "export class PaneSignals" web/window/pane_signals.ts`
- `sh -c '! grep -nE "Signal.PANE_|focusCause|bindHow|startPanes|lastDrawn\." web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/pane_signals.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/pane_signals.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent signals`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`

No spec mounts `App`.

## observation contract

At the close of the pass: the gates `pane_signals`, `run_panes`, `delegate_pane`, `trace_files`, `trace_reader`, `invariant_signals` and `window_trace_characterization`.

## done criteria

`App` writes no `PANE_` signal itself.

## notes

`PANE_OPENED` for pane 1 is written by `web/window/boot.ts`, which is why the start leaves it out.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

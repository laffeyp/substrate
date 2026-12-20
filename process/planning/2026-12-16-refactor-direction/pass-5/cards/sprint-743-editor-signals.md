# Sprint 743 — the record of the editor view

```yaml
---
id: 743
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Extract Class: the writing of `EDITOR_OPENED`, `EDITOR_CLOSED` and `EDITOR_DRAWN`, with the pixel anchors that repeat the last one, leaves `web/app/App.tsx` for the class `EditorSignals` in `web/window/editor_signals.ts`. The step that leaves the editor when its session is gone stays in `App`, because it changes the state.

## prerequisites

- 742

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 742 leaves it
- `web/editor/editor_pane_state.ts`, `web/editor/editor_drawn.ts`, `web/editor/editor_groups.ts`
- `web/editor/instrumentation/pixel_anchor.ts`, the types `Anchor`, `Anchor2` and `Anchor3`

## signal contract

### Emits

none new — behavior-preserving. The three tags keep their moments, their payloads and the order of each payload's fields.

### Consumes

- the files above

### Invariants

- `EDITOR_DRAWN` is written only when its payload differs from the last, and after each opening.
- The anchors carry the `proc_seq` of the `EDITOR_DRAWN` they repeat, which the gates read from the pixels.

## artifact contract

### Files created

`web/window/editor_signals.ts`, whole:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The trace's record of the editor view: when a pane's editor opens and closes, and what it draws.
// What it draws is also kept in the pane's editor state as the anchors the editor paints in its
// corner, so that a screenshot can be read against the trace.

import type { EditorDrawnFields } from "../editor/editor_drawn";
import { groupLayout } from "../editor/editor_groups";
import { editorFor, type EditorState } from "../editor/editor_pane_state";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { settings } from "../surface/viewer_settings";
import {
  EditorDrawnBinding,
  EditorDrawnDock,
  EditorDrawnLeftTab,
  EditorDrawnMode,
  EditorDrawnShowing,
  EditorOpenedBinding,
  Signal,
  type SignalPayloads,
} from "../vocabulary/signals.gen";
import { paneOf, type AppState } from "./app_state";
import { editorBase } from "./open_view";

type EditorDrawn = SignalPayloads[Signal.EDITOR_DRAWN];

const FOLLOW_MARKS_PAINTED = 15;

function drawnMode(mode: string | null): EditorDrawnMode {
  if (!mode) return EditorDrawnMode.NONE;
  if (mode.startsWith("visual")) return EditorDrawnMode.VISUAL;
  if (mode === "insert") return EditorDrawnMode.INSERT;
  return mode === "replace" ? EditorDrawnMode.REPLACE : EditorDrawnMode.NORMAL;
}

function editorDrawn(shown: EditorState, paneId: number): EditorDrawn {
  return {
    tab_count: shown.tabs.length,
    left_folded: shown.folded.left,
    right_folded: shown.folded.right,
    bottom_folded: shown.folded.bottom,
    showing: shown.showing === "meta" ? EditorDrawnShowing.LENSES : EditorDrawnShowing.SPINE,
    left_tab: shown.leftTab as EditorDrawnLeftTab,
    binding: settings.getSnapshot().binding as EditorDrawnBinding,
    mode: drawnMode(shown.mode),
    unsaved: shown.unsaved.length,
    conflict: !!shown.conflict && shown.conflict === shown.active,
    follow_marks: shown.follow.length,
    dock: shown.dock === "right" ? EditorDrawnDock.RIGHT : EditorDrawnDock.BOTTOM,
    sides_swapped: shown.swapped,
    focus: shown.focus.on,
    tree_rows: shown.treeRows,
    modified_dots: shown.modifiedDots,
    outline_rows: shown.inspector.outlineRows,
    hunks: shown.inspector.hunks,
    activity_rows: shown.inspector.activityRows,
    history_rows: shown.inspector.historyRows,
    groups: groupLayout(paneId).getSnapshot().cells.length,
  };
}

function anchorsOf(
  seq: number,
  drawn: EditorDrawn,
): Pick<EditorDrawnFields, "anchor" | "anchor2" | "anchor3"> {
  return {
    anchor: {
      seq,
      tree_rows: drawn.tree_rows,
      modified_dots: drawn.modified_dots,
      left_folded: drawn.left_folded,
      right_folded: drawn.right_folded,
      bottom_folded: drawn.bottom_folded,
      dock_right: drawn.dock === EditorDrawnDock.RIGHT,
      sides_swapped: drawn.sides_swapped,
      focus: drawn.focus,
    },
    anchor3: {
      seq,
      mode: drawn.mode,
      binding: drawn.binding,
      unsaved: drawn.unsaved,
      conflict: drawn.conflict,
      meta: drawn.showing === EditorDrawnShowing.LENSES,
      follow_marks: Math.min(FOLLOW_MARKS_PAINTED, drawn.follow_marks),
      left_tab: drawn.left_tab,
    },
    anchor2: {
      seq,
      tab_count: drawn.tab_count,
      outline_rows: drawn.outline_rows,
      hunks: drawn.hunks,
      activity_rows: drawn.activity_rows,
      history_rows: drawn.history_rows,
    },
  };
}

export class EditorSignals {
  private lastDrawn: string | null = null;

  noteChange(before: AppState, now: AppState): void {
    const wasOpen = editorBase(before.vs);
    const isOpen = editorBase(now.vs);
    const stays = wasOpen && isOpen && before.focused === now.focused;
    if (stays) return;
    if (wasOpen && paneOf(now, before.focused)) this.noteClosed(before.focused);
    if (isOpen) this.noteOpened(now.focused);
  }

  noteDrawn(paneId: number): void {
    const editor = editorFor(paneId);
    const drawn = editorDrawn(editor.getSnapshot(), paneId);
    const key = JSON.stringify(drawn);
    if (key === this.lastDrawn) return;
    this.lastDrawn = key;
    const written = emitSignal(Signal.EDITOR_DRAWN, drawn, { pane_id: paneId });
    editor.set(anchorsOf(written.proc_seq, drawn));
  }

  private noteClosed(paneId: number): void {
    emitSignal(
      Signal.EDITOR_CLOSED,
      { tab_count: editorFor(paneId).getSnapshot().tabs.length },
      { pane_id: paneId },
    );
  }

  private noteOpened(paneId: number): void {
    emitSignal(
      Signal.EDITOR_OPENED,
      { binding: settings.getSnapshot().binding as EditorOpenedBinding },
      { pane_id: paneId },
    );
    this.lastDrawn = null;
  }
}
```

### Files modified

`web/app/App.tsx`:

1. Delete the field `lastEditorDrawn`, the method `noteEditor` and the function `drawnMode`. After the field `paneSignals` add `private readonly editorSignals = new EditorSignals();`.
2. In `didUpdate` the line `this.noteEditor(prevState);` becomes

```tsx
    this.editorSignals.noteChange(prevState, this.state);
    if (
      editorBase(this.state.vs) &&
      !snapshotOf(this.state, this.state.focused)?.sessionId
    )
      this.viewChanges.show("panes", ViewChangedCause.CLOSE);
    else if (this.state.vs.view === "editor") this.editorSignals.noteDrawn(this.state.focused);
```

3. Imports: the import of `"../editor/editor_pane_state"` becomes `import { editor as editorStore, editorFor } from "../editor/editor_pane_state";`; delete `import { groupLayout } from "../editor/editor_groups";`; take `EditorDrawnBinding`, `EditorDrawnMode`, `EditorOpenedBinding`, `EditorDrawnDock`, `EditorDrawnLeftTab`, `EditorDrawnShowing` and `type SignalPayloads` out of the import of `"../vocabulary/signals.gen"`. Before the import of `PaneSignals` add `import { EditorSignals } from "../window/editor_signals";`.

Settings the move takes with it:

4. `.dependency-cruiser-known-violations.json`: add, last in the list:

```json
  {
    "type": "dependency",
    "from": "web/app/App.tsx",
    "to": "web/window/editor_signals.ts",
    "unresolvedTo": "../window/editor_signals",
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

5. `scripts/baselines/entries/window-app.json`: the value of `"substrate-ui/web/app/App.tsx"` becomes the size `scripts/check_file_size.py` prints, about 1800.

### Content assertions

- `grep -q "export class EditorSignals" web/window/editor_signals.ts`
- `sh -c '! grep -nE "Signal.EDITOR_(OPENED|CLOSED|DRAWN)|drawnMode|lastEditorDrawn" web/app/App.tsx'`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/window/editor_signals.ts web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/window/editor_signals.ts web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent signals`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `npx tsx --test web/editor/instrumentation/__tests__/pixel_anchor.spec.ts web/editor/__tests__/editor_pane_state.spec.ts`

## observation contract

At the close of the pass: the gates `editor_view`, `editor_layout`, `editor_folds`, `editor_status`, `editor_two_panes`, `editor_one_session_two_panes`, `editor_left_tabs` and `editor_inspector`.

## done criteria

`App` writes none of the three tags, and keeps the one decision to leave an editor that has no session.

## notes

The old test for a closing was `was && (!is || moved)` and for an opening `is && (!was || moved)`, where `moved` is `was && is` and another pane focused. Both are false exactly when the editor is open before and after on one pane, or closed both times; `stays` and the two guards say the same. `noteEditor` called `editorFor(s.focused)` on every commit, which made an empty editor state for a pane whose editor was not open; `editorFor` makes the same state when it is first asked for.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] Two files, one concept.

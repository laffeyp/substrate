---
id: 783
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 783 — the columns' sizes are a hook

## scope

In substrate-ui, the state of the editor columns' sizes and the drag that changes them move from `EditorArea` to the hook `useColumnSizes` in `web/editor/use_column_sizes.ts`. The hook reads the sizes kept in `localStorage` when the view opens, follows a drag within the view, keeps the sizes when the drag ends and emits EDITOR_COLUMN_RESIZED, as the component does today.

## prerequisites

- 782 (changes `EditorArea.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/EditorArea.tsx`
- `web/editor/column_sizes.ts`
- `web/editor/centre/use_find.ts`, a hook of the editor as it is written here
- `eslint-suppressions.json`, the entry of `web/editor/EditorArea.tsx`

## signal contract

### Emits

- none — behavior-preserving (EDITOR_COLUMN_RESIZED is emitted from its new module with the same payload)

### Consumes

- the files under `context_files`

### Invariants

- The sizes are saved before EDITOR_COLUMN_RESIZED is emitted.
- A drag ends on `lostpointercapture` alone; `pointerup` and `pointercancel` only say how it ended.
- `ended` is `pointerup`, else `cancelled`, else `blurred` when the document has no focus, else `capture_lost`.
- A drag of the docked terminal, `side`, is recorded as `bottom`.

## artifact contract

### Files created

- `web/editor/use_column_sizes.ts`

### Files modified

- `web/editor/EditorArea.tsx`
- `eslint-suppressions.json`, `scripts/baselines/entries/window-editor-area.json` (settings)

### Edits

**`web/editor/use_column_sizes.ts`**, the whole file:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The sizes of the editor's columns: read when the view opens, changed by dragging a column's edge,
// and kept when the drag ends.

import * as React from "react";
import { clampSize, loadSizes, saveSizes, type EditorSizes } from "./column_sizes";
import type { EditorState } from "./editor_pane_state";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import {
  EditorColumnResizedColumn,
  EditorColumnResizedEnded,
  Signal,
} from "../vocabulary/signals.gen";

type SizedColumn = keyof EditorSizes;

const storage = (): Storage | null => {
  try {
    return window.localStorage;
  } catch {
    return null;
  }
};

function growth(column: SizedColumn, right: number, down: number, swapped: boolean): number {
  if (column === "bottom") return -down;
  if (column === "side") return -right;
  const atStart = column === "left" ? !swapped : swapped;
  return atStart ? right : -right;
}

function dragEnd(released: boolean, cancelled: boolean): EditorColumnResizedEnded {
  if (released) return EditorColumnResizedEnded.POINTERUP;
  if (cancelled) return EditorColumnResizedEnded.CANCELLED;
  return document.hasFocus()
    ? EditorColumnResizedEnded.CAPTURE_LOST
    : EditorColumnResizedEnded.BLURRED;
}

export function useColumnSizes(
  paneId: number,
  dock: EditorState["dock"],
  swapped: boolean,
): {
  sizes: EditorSizes;
  view: React.RefObject<HTMLDivElement>;
  grab: (column: SizedColumn, event: React.PointerEvent) => void;
} {
  const [sizes, setSizes] = React.useState<EditorSizes>(() => loadSizes("code", storage()));
  const view = React.useRef<HTMLDivElement>(null);
  const grab = (column: SizedColumn, event: React.PointerEvent) => {
    event.preventDefault();
    const handle = event.currentTarget as HTMLElement;
    handle.setPointerCapture(event.pointerId);
    const start = { right: event.clientX, down: event.clientY, size: sizes[column] };
    let now = sizes;
    let released = false;
    let cancelled = false;
    const move = (moved: PointerEvent) => {
      const bounds = view.current!.getBoundingClientRect();
      const grown = growth(
        column,
        moved.clientX - start.right,
        moved.clientY - start.down,
        swapped,
      );
      now = {
        ...now,
        [column]: clampSize(column, start.size + grown, now, bounds, dock === "right"),
      };
      setSizes(now);
    };
    const release = () => {
      released = true;
    };
    const cancel = () => {
      cancelled = true;
    };
    const end = () => {
      handle.removeEventListener("pointermove", move);
      handle.removeEventListener("pointerup", release);
      handle.removeEventListener("pointercancel", cancel);
      handle.removeEventListener("lostpointercapture", end);
      const ended = dragEnd(released, cancelled);
      saveSizes("code", now, storage());
      emitSignal(
        Signal.EDITOR_COLUMN_RESIZED,
        {
          column: (column === "side" ? "bottom" : column) as EditorColumnResizedColumn,
          size: now[column],
          ended,
        },
        { pane_id: paneId },
      );
    };
    handle.addEventListener("pointermove", move);
    handle.addEventListener("pointerup", release);
    handle.addEventListener("pointercancel", cancel);
    handle.addEventListener("lostpointercapture", end);
  };
  return { sizes, view, grab };
}
```

**`web/editor/EditorArea.tsx`**, the imports. Old:

```tsx
import { CENTRE_MIN, clampSize, loadSizes, saveSizes, type EditorSizes } from "./column_sizes";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import {
  EditorColumnFoldedCause,
  EditorColumnResizedColumn,
  EditorColumnResizedEnded,
  Signal,
} from "../vocabulary/signals.gen";
```

New:

```tsx
import { CENTRE_MIN } from "./column_sizes";
import { useColumnSizes } from "./use_column_sizes";
import { EditorColumnFoldedCause } from "../vocabulary/signals.gen";
```

**`web/editor/EditorArea.tsx`**: delete the whole of `const storage`, from `const storage = (): Storage | null => {` to its `};`, and the blank line after it.

**`web/editor/EditorArea.tsx`**, in `EditorArea`: delete the line

```tsx
  const [sizes, setSizes] = React.useState<EditorSizes>(() => loadSizes("code", storage()));
```

**`web/editor/EditorArea.tsx`**, in `EditorArea`. Old:

```tsx
  const { folded, dock, swapped } = ed;
```

New:

```tsx
  const { folded, dock, swapped } = ed;
  const { sizes, view, grab } = useColumnSizes(paneId, dock, swapped);
```

**`web/editor/EditorArea.tsx`**, in `EditorArea`: delete everything from

```tsx
  const viewRef = React.useRef<HTMLDivElement>(null);
  const atStart = { left: !swapped, right: swapped };
```

to the end of `grab`, whose last two lines are

```tsx
    el.addEventListener("lostpointercapture", end);
  };
```

and leave one blank line before `const tab = ed.leftTab;`.

**`web/editor/EditorArea.tsx`**, the root element. Old:

```tsx
      ref={viewRef}
```

New:

```tsx
      ref={view}
```

**`eslint-suppressions.json`**, in the entry of `web/editor/EditorArea.tsx`. Old:

```json
    "id-length": {
      "count": 2
    }
```

New:

```json
    "id-length": {
      "count": 1
    }
```

**`scripts/baselines/entries/window-editor-area.json`**, the whole file:

```json
{
  "file_size": {
    "substrate-ui/web/editor/EditorArea.tsx": 570
  },
  "names": {
    "substrate-ui/web/editor/EditorArea.tsx": 1
  }
}
```

Then `npx prettier --write web/editor/use_column_sizes.ts web/editor/EditorArea.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function useColumnSizes(" web/editor/use_column_sizes.ts`
- `sh -c '! grep -nE "addEventListener|localStorage|viewRef|emitSignal" web/editor/EditorArea.tsx'`
- `grep -n "useColumnSizes(paneId, dock, swapped)" web/editor/EditorArea.tsx`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npm run --silent signals` returns 0
- `npx eslint web/editor/use_column_sizes.ts web/editor/EditorArea.tsx` returns 0
- `npx prettier --check web/editor/use_column_sizes.ts web/editor/EditorArea.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/column_sizes.spec.ts` returns 0

## observation contract

The window gate `editor_resize` runs at the close of the pass: it drags each edge, compares the box, the divider's pixels and EDITOR_COLUMN_RESIZED, and loses a drag's capture to read `capture_lost`.

## done criteria

`EditorArea` asks `useColumnSizes` for the sizes, the view's ref and the grab, and holds no pointer code.

## notes

- Existing parts used: `loadSizes`, `saveSizes` and `clampSize` of `column_sizes.ts`. `clampSize` reads `width` and `height` of the view; a `DOMRect` has both.
- The state hook is called after the component's subscriptions instead of before them. It has no effect, so no effect changes its order.
- Named as `centre/use_find.ts` and `centre/use_shown_file.ts` are. It is a `.ts` module and imports no component (`editor-module-imports-component`).
- The settings do not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no new tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gate of the close.
- [x] At most two files modified, one concept.

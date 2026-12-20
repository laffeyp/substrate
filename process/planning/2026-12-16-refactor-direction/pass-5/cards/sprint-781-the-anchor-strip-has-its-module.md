---
id: 781
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 781 — the anchor strip has its module

## scope

In substrate-ui, the component `AnchorStrip` moves from `web/editor/EditorArea.tsx` to `web/editor/AnchorStrip.tsx`. The strip draws the same three rows of cells with the same attributes, so the pixel anchor decodes as before. The three copies of the loop that draws a row's cells become one component, `Cells`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/EditorArea.tsx`
- `web/editor/editor_pane_state.ts`
- `web/editor/instrumentation/pixel_anchor.ts`
- `eslint-suppressions.json`, the entries of `web/editor/`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The strip reads the shown pane's store, `editor` of `editor_pane_state`, as it does today, and not the store of one pane.
- The rows stand in the order 3, 2, 1, with `data-editor-anchor`, `data-editor-anchor3` and `data-editor-anchor2` as they are.
- `AnchorStrip` stays the first child of the view.

## artifact contract

### Files created

- `web/editor/AnchorStrip.tsx`
- `scripts/baselines/entries/window-editor-area.json` (setting)

### Files modified

- `web/editor/EditorArea.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/AnchorStrip.tsx`**, the whole file:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The editor view's last EDITOR_DRAWN record, painted as rows of cells at the view's bottom-left
// corner, where a gate reads it back from a screenshot.

import * as React from "react";
import { editor } from "./editor_pane_state";
import {
  ANCHOR_CELL,
  ANCHOR_ONE,
  ANCHOR_ZERO,
  encodeAnchor,
  encodeAnchor2,
  encodeAnchor3,
} from "./instrumentation/pixel_anchor";

const ROW: React.CSSProperties = { display: "flex", height: ANCHOR_CELL };

function Cells({ bits }: { bits: readonly number[] }): React.ReactElement {
  return (
    <>
      {bits.map((bit, index) => (
        <div
          key={index}
          style={{
            width: ANCHOR_CELL,
            height: ANCHOR_CELL,
            background: bit ? ANCHOR_ONE : ANCHOR_ZERO,
          }}
        />
      ))}
    </>
  );
}

export function AnchorStrip(): React.ReactElement | null {
  const { anchor, anchor2, anchor3 } = React.useSyncExternalStore(
    editor.subscribe,
    editor.getSnapshot,
    editor.getSnapshot,
  );
  if (!anchor) return null;
  return (
    <div
      data-editor-anchor={String(anchor.seq)}
      aria-hidden="true"
      style={{
        position: "absolute",
        left: 0,
        bottom: 0,
        display: "flex",
        flexDirection: "column",
        pointerEvents: "none",
        zIndex: 1,
      }}
    >
      {anchor3 && (
        <div data-editor-anchor3={String(anchor3.seq)} style={ROW}>
          <Cells bits={encodeAnchor3(anchor3)} />
        </div>
      )}
      {anchor2 && (
        <div data-editor-anchor2={String(anchor2.seq)} style={ROW}>
          <Cells bits={encodeAnchor2(anchor2)} />
        </div>
      )}
      <div style={ROW}>
        <Cells bits={encodeAnchor(anchor)} />
      </div>
    </div>
  );
}
```

**`web/editor/EditorArea.tsx`**, lines 30–37. Old:

```tsx
import {
  ANCHOR_CELL,
  ANCHOR_ONE,
  ANCHOR_ZERO,
  encodeAnchor,
  encodeAnchor2,
  encodeAnchor3,
} from "./instrumentation/pixel_anchor";
```

New:

```tsx
import { AnchorStrip } from "./AnchorStrip";
```

**`web/editor/EditorArea.tsx`**, lines 41–43. Old:

```tsx
import { editor as shownEditor, editorFor, showEditorFor } from "./editor_pane_state";
import { focusGroup, groupLayout } from "./editor_groups";
const editor = shownEditor;
```

New:

```tsx
import { editorFor, showEditorFor } from "./editor_pane_state";
import { focusGroup, groupLayout } from "./editor_groups";
```

**`web/editor/EditorArea.tsx`**, lines 157–223: delete the whole function `AnchorStrip`, from `function AnchorStrip(): React.ReactElement | null {` to its closing `}`, and the blank line after it. Nothing else in the file uses the store `editor` outside a function that declares its own.

**`eslint-suppressions.json`**, a new entry directly before `"web/editor/BytesView.tsx": {`:

```json
  "web/editor/AnchorStrip.tsx": {
    "@typescript-eslint/unbound-method": {
      "count": 3
    }
  },
```

**`eslint-suppressions.json`**, the entry of `EditorArea.tsx`. Old:

```json
  "web/editor/EditorArea.tsx": {
    "@typescript-eslint/no-unnecessary-type-assertion": {
      "count": 1
    },
    "@typescript-eslint/unbound-method": {
      "count": 15
    },
    "complexity": {
      "count": 3
    },
    "id-length": {
      "count": 5
    }
  },
```

New:

```json
  "web/editor/EditorArea.tsx": {
    "@typescript-eslint/no-unnecessary-type-assertion": {
      "count": 1
    },
    "@typescript-eslint/unbound-method": {
      "count": 12
    },
    "complexity": {
      "count": 3
    },
    "id-length": {
      "count": 2
    }
  },
```

**`scripts/baselines/entries/window-editor-area.json`**, the whole file:

```json
{
  "file_size": {
    "substrate-ui/web/editor/EditorArea.tsx": 760
  }
}
```

Then `npx prettier --write web/editor/AnchorStrip.tsx web/editor/EditorArea.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function AnchorStrip(): React.ReactElement | null {" web/editor/AnchorStrip.tsx`
- `sh -c '! grep -nE "encodeAnchor|shownEditor|function AnchorStrip" web/editor/EditorArea.tsx'`
- `grep -n "<AnchorStrip />" web/editor/EditorArea.tsx`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/AnchorStrip.tsx web/editor/EditorArea.tsx` returns 0
- `npx prettier --check web/editor/AnchorStrip.tsx web/editor/EditorArea.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/instrumentation/__tests__/pixel_anchor.spec.ts web/editor/__tests__/editor_pane_state.spec.ts` returns 0

## observation contract

The window gates run at the close of the pass: `editor_view`, `editor_layout`, `editor_tree` and `editor_left_tabs` decode the strip from a screenshot and compare it with EDITOR_DRAWN.

## done criteria

`AnchorStrip` stands in its own module, and `EditorArea.tsx` imports it.

## notes

- Existing parts used: `editor` of `editor_pane_state.ts`, the encoders and cell constants of `pixel_anchor.ts`.
- `scripts/baselines/entries/` holds a card's changes to the shared baselines; `scripts/baselines/entries.py` reads them.
- The two settings files do not count toward the card's two files: a check that names a moved piece is changed by the card that moves it (`FORM-substrate-ui.md`, "What a move takes with it").

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gates of the close.
- [x] At most two files modified, one concept.

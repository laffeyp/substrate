---
id: 782
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 782 — the frame of a column

## scope

In substrate-ui, what frames a column of the editor view moves from `web/editor/EditorArea.tsx` to `web/editor/EditorColumn.tsx`: the rail it folds to (`Rail`), the handle that resizes it (`Handle`), the height of its tab row (`TAB_ROW`), and the colours and text styles its parts share (`SUNK`, `DIVIDER`, `LABEL`, `GLYPH`). `EDITOR_SIZES` goes: `tabRow` is `TAB_ROW`, `centreMin` is `CENTRE_MIN` of `column_sizes.ts`, which has the same value, and nothing reads the other three.

## prerequisites

- 781 (changes `EditorArea.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/EditorArea.tsx`
- `web/editor/editor_layout.ts`
- `web/editor/column_sizes.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A rail is 26 px wide, its tab row 26 px high, and the centre at least 240 px wide, as today.
- A click on a rail calls `foldColumn` with the cause `RAIL`.

## artifact contract

### Files created

- `web/editor/EditorColumn.tsx`

### Files modified

- `web/editor/EditorArea.tsx`
- `scripts/baselines/entries/window-editor-area.json` (setting)

### Edits

**`web/editor/EditorColumn.tsx`**, the whole file:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The frame of a column of the editor view: the rail it folds to, the handle that resizes it, the
// height of its tab row, and the colours and text styles its parts share.

import * as React from "react";
import type { EditorSizes } from "./column_sizes";
import { foldColumn, type Column } from "./editor_layout";
import { EditorColumnFoldedCause } from "../vocabulary/signals.gen";

export const SUNK = "#1a1c20";
export const DIVIDER = "1px solid #2d2f33";
export const TAB_ROW = 26;
export const LABEL: React.CSSProperties = {
  fontSize: 10,
  letterSpacing: ".08em",
  color: "#62676f",
  whiteSpace: "nowrap",
};
export const GLYPH: React.CSSProperties = {
  color: "#62676f",
  fontSize: 10,
  cursor: "pointer",
  padding: "0 4px",
  flex: "none",
};
const RAIL = 26;

export function Rail({
  column,
  label,
  start,
  paneId,
}: {
  column: Column;
  label: string;
  start: boolean;
  paneId: number;
}): React.ReactElement {
  return (
    <div
      data-editor-rail={column}
      onClick={() => foldColumn(column, false, EditorColumnFoldedCause.RAIL, paneId)}
      title={label.toLowerCase()}
      style={{
        width: RAIL,
        flex: "none",
        background: SUNK,
        [start ? "borderRight" : "borderLeft"]: DIVIDER,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        cursor: "pointer",
        minHeight: 0,
      }}
    >
      <div
        style={{
          height: TAB_ROW,
          display: "flex",
          alignItems: "center",
          color: "#62676f",
          fontSize: 10,
        }}
      >
        {start ? "▸" : "◂"}
      </div>
      <div
        style={{
          writingMode: "vertical-rl",
          transform: start ? "rotate(180deg)" : undefined,
          ...LABEL,
          marginTop: 6,
        }}
      >
        {label}
      </div>
    </div>
  );
}

export function Handle({
  column,
  across,
  onGrab,
}: {
  column: keyof EditorSizes;
  across: boolean;
  onGrab: (column: keyof EditorSizes, event: React.PointerEvent) => void;
}): React.ReactElement {
  return (
    <div
      style={{
        position: "relative",
        flex: "none",
        width: across ? undefined : 0,
        height: across ? 0 : undefined,
        zIndex: 2,
      }}
    >
      <div
        data-editor-resize={column === "side" ? "bottom" : column}
        onPointerDown={(event) => onGrab(column, event)}
        style={
          across
            ? { position: "absolute", left: 0, right: 0, top: -3, height: 6, cursor: "row-resize" }
            : { position: "absolute", top: 0, bottom: 0, left: -3, width: 6, cursor: "col-resize" }
        }
      />
    </div>
  );
}
```

**`web/editor/EditorArea.tsx`**, the import of `editor_layout`. Old:

```tsx
import { foldColumn, type Column } from "./editor_layout";
```

New:

```tsx
import { DIVIDER, GLYPH, Handle, LABEL, Rail, SUNK, TAB_ROW } from "./EditorColumn";
import { foldColumn } from "./editor_layout";
```

**`web/editor/EditorArea.tsx`**, the import of `column_sizes`. Old:

```tsx
import { clampSize, loadSizes, saveSizes, type EditorSizes } from "./column_sizes";
```

New:

```tsx
import { CENTRE_MIN, clampSize, loadSizes, saveSizes, type EditorSizes } from "./column_sizes";
```

**`web/editor/EditorArea.tsx`**, four deletions, each with the blank line after it:

1. `const RAIL = 26;` and the whole of `const GLYPH`, which follow the imports.
2. The whole function `Rail`, which follows them.
3. The whole function `Handle`, which follows `storage`.
4. The whole of `export const EDITOR_SIZES`.

**`web/editor/EditorArea.tsx`**, the colours. Old:

```tsx
const SUNK = "#1a1c20";
const SELECT = "#2e3138";
const DIVIDER = "1px solid #2d2f33";
const LABEL: React.CSSProperties = {
  fontSize: 10,
  letterSpacing: ".08em",
  color: "#62676f",
  whiteSpace: "nowrap",
};
```

New:

```tsx
const SELECT = "#2e3138";
```

**`web/editor/EditorArea.tsx`**, four uses. The two lines `height: EDITOR_SIZES.tabRow,`, in `filesColumn` and in `inspectorColumn`, become:

```tsx
            height: TAB_ROW,
```

In the centre column, `minWidth: EDITOR_SIZES.centreMin,` becomes:

```tsx
          minWidth: CENTRE_MIN,
```

In `Groups`, `tabRow={EDITOR_SIZES.tabRow}` becomes:

```tsx
            tabRow={TAB_ROW}
```

**`scripts/baselines/entries/window-editor-area.json`**. Old:

```json
    "substrate-ui/web/editor/EditorArea.tsx": 760
```

New:

```json
    "substrate-ui/web/editor/EditorArea.tsx": 650
```

Then `npx prettier --write web/editor/EditorColumn.tsx web/editor/EditorArea.tsx`, and stage the files.

### Content assertions

- `grep -nE "^export function (Rail|Handle)\(" web/editor/EditorColumn.tsx`
- `sh -c '! grep -nE "EDITOR_SIZES|^function (Rail|Handle)|^const (RAIL|GLYPH|SUNK|DIVIDER|LABEL)" web/editor/EditorArea.tsx'`
- `sh -c '! git grep -n EDITOR_SIZES -- web harness electron scripts'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/EditorColumn.tsx web/editor/EditorArea.tsx` returns 0
- `npx prettier --check web/editor/EditorColumn.tsx web/editor/EditorArea.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/column_sizes.spec.ts` returns 0

## observation contract

The window gates run at the close of the pass: `editor_folds` and `editor_layout` fold each column to its rail and back, `editor_resize` drags each handle.

## done criteria

The frame of a column is in `EditorColumn.tsx`, and `EditorArea.tsx` holds no copy of it.

## notes

- Existing parts used: `foldColumn` and `Column` of `editor_layout.ts`, `CENTRE_MIN` and `EditorSizes` of `column_sizes.ts` (rule 12; rule 16 for the size that was written twice).
- `EDITOR_SIZES.left`, `right` and `bottom` repeated `DEFAULT_SIZES` of `column_sizes.ts`; no file read them.
- The lint suppressions of `EditorArea.tsx` do not change: none of their findings is in the moved lines, and the new file has none.
- The setting does not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gates of the close.
- [x] At most two files modified, one concept.

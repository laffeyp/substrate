---
id: 787
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 787 — the grid of groups

## scope

In substrate-ui, the component `Groups`, which lays out the editor's groups and takes a tab dropped on one, moves from `web/editor/EditorArea.tsx` to `web/editor/EditorGroups.tsx` as `EditorGroups`.

## prerequisites

- 786 (changes `EditorArea.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/EditorArea.tsx`
- `web/editor/editor_groups.ts`
- `web/editor/tabs.ts`
- `eslint-suppressions.json`, the entries of `web/editor/`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A press anywhere in a group's cell focuses the group before the press reaches what is in it.
- A tab of another pane dropped on a group is taken and goes nowhere, as today.
- The cells keep their keys, so a split or a close keeps the other groups mounted.

## artifact contract

### Files created

- `web/editor/EditorGroups.tsx`

### Files modified

- `web/editor/EditorArea.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/EditorGroups.tsx`**, the whole file:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The editor's groups on their grid: each cell holds one centre, takes the focus when it is pressed
// and takes a tab dropped on it.

import * as React from "react";
import { EditorCentre } from "./EditorCentre";
import { SUNK, TAB_ROW } from "./EditorColumn";
import { focusGroup, groupLayout } from "./editor_groups";
import { moveTab, TAB_TYPE } from "./tabs";
import { trackList } from "../surface/tiling";

function allowTab(event: React.DragEvent): void {
  if (!event.dataTransfer.types.includes(TAB_TYPE)) return;
  event.preventDefault();
  event.dataTransfer.dropEffect = "move";
}

function dropTab(event: React.DragEvent, paneId: number, group: number): void {
  const raw = event.dataTransfer.getData(TAB_TYPE);
  if (!raw) return;
  event.preventDefault();
  const tab = JSON.parse(raw) as { paneId: number; group: number; rel: string };
  if (tab.paneId === paneId) moveTab(paneId, tab.group, group, tab.rel);
}

export function EditorGroups({
  paneId,
  sessionId,
  ground,
}: {
  paneId: number;
  sessionId: string;
  ground: string;
}): React.ReactElement {
  const layout = groupLayout(paneId);
  const { cells, grid } = React.useSyncExternalStore(
    layout.subscribe,
    layout.getSnapshot,
    layout.getSnapshot,
  );
  return (
    <div
      data-editor-groups={String(cells.length)}
      style={{
        flex: "1 1 0",
        display: "grid",
        gridTemplateColumns: trackList(grid.colW),
        gridTemplateRows: trackList(grid.rowW),
        gap: 1,
        background: SUNK,
        minHeight: 0,
        minWidth: 0,
      }}
    >
      {cells.map((cell) => (
        <div
          key={cell.id}
          data-editor-group-cell={String(cell.id)}
          onPointerDownCapture={() => focusGroup(paneId, cell.id)}
          onDragOver={allowTab}
          onDrop={(event) => dropTab(event, paneId, cell.id)}
          style={{
            gridColumn: `${cell.col} / span ${cell.cw}`,
            gridRow: `${cell.row} / span ${cell.rh}`,
            display: "flex",
            flexDirection: "column",
            minHeight: 0,
            minWidth: 0,
            background: ground,
          }}
        >
          <EditorCentre paneId={paneId} sessionId={sessionId} tabRow={TAB_ROW} group={cell.id} />
        </div>
      ))}
    </div>
  );
}
```

**`web/editor/EditorArea.tsx`**, the imports. Delete these lines:

```tsx
import { EditorCentre } from "./EditorCentre";
import { moveTab, TAB_TYPE } from "./tabs";
import { trackList } from "../surface/tiling";
import { focusGroup, groupLayout } from "./editor_groups";
```

Old:

```tsx
import { Handle, Rail, SUNK, TAB_ROW } from "./EditorColumn";
```

New:

```tsx
import { Handle, Rail } from "./EditorColumn";
import { EditorGroups } from "./EditorGroups";
```

The imports of the file then read, in this order:

```tsx
import * as React from "react";
import { LOOK } from "../surface/appearance/look";
import { LeftColumn } from "./LeftColumn";
import { QuickOpen } from "./QuickOpen";
import { EditFollow } from "./EditFollow";
import { Handle, Rail } from "./EditorColumn";
import { EditorGroups } from "./EditorGroups";
import { EditorSill, EditorTerminal } from "./EditorTerminal";
import { StatusLine } from "./StatusLine";
import { AnchorStrip } from "./AnchorStrip";
import { RightColumn } from "./RightColumn";
import { editorFor, showEditorFor } from "./editor_pane_state";
import { settings } from "../surface/viewer_settings";
import { CENTRE_MIN } from "./column_sizes";
import { useColumnSizes } from "./use_column_sizes";
import { shell } from "../app/state/shell";
```

**`web/editor/EditorArea.tsx`**, in the centre column. Old:

```tsx
        <Groups paneId={paneId} sessionId={sessionId} ground={LOOK[look].ground} />
```

New:

```tsx
        <EditorGroups paneId={paneId} sessionId={sessionId} ground={LOOK[look].ground} />
```

**`web/editor/EditorArea.tsx`**: delete the whole function `Groups` at the end of the file, and the blank line before it.

**`eslint-suppressions.json`**, the entry of `web/editor/EditorArea.tsx`, and the entry of `web/editor/EditorGroups.tsx` after the one of `web/editor/EditorCentre.tsx`. Old:

```json
  "web/editor/EditorArea.tsx": {
    "@typescript-eslint/unbound-method": {
      "count": 12
    },
```

New:

```json
  "web/editor/EditorArea.tsx": {
    "@typescript-eslint/unbound-method": {
      "count": 9
    },
```

Added directly before `"web/editor/FileTree.tsx": {`:

```json
  "web/editor/EditorGroups.tsx": {
    "@typescript-eslint/unbound-method": {
      "count": 3
    }
  },
```

Then `npx prettier --write web/editor/EditorGroups.tsx web/editor/EditorArea.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function EditorGroups({" web/editor/EditorGroups.tsx`
- `sh -c '! grep -nE "function Groups|TAB_TYPE|trackList" web/editor/EditorArea.tsx'`
- `sh -c 'test $(wc -l < web/editor/EditorArea.tsx) -lt 200'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/EditorGroups.tsx web/editor/EditorArea.tsx` returns 0
- `npx prettier --check web/editor/EditorGroups.tsx web/editor/EditorArea.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/editor_groups.spec.ts web/editor/__tests__/editor_group_stores.spec.ts` returns 0

## observation contract

The window gates run at the close of the pass: `editor_groups` splits, focuses and closes groups and drags a tab between them, `editor_centre` reads a group's centre.

## done criteria

`EditorArea.tsx` arranges the areas of the editor view and holds none of them.

## notes

- Existing parts used: `groupLayout` and `focusGroup` of `editor_groups.ts`, `moveTab` and `TAB_TYPE` of `tabs.ts`, `trackList` of `surface/tiling.ts`, `EditorCentre`.
- The component's file stands to `editor_groups.ts` as `StatusLine.tsx` stands to `status_line_text.ts`: the component draws what the module holds.
- The setting does not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gates of the close.
- [x] At most two files modified, one concept.

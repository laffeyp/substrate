---
id: 795
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 795 — a row of the tree

## scope

In substrate-ui, the drawing of one row of the files tree moves from `FileTree` to the component `TreeRow` in `web/editor/TreeRow.tsx`, with the row's height and indents, the lit letters of a found name, the badge of a closed folder's matches and the dot of a change. `FileTree` works out what each row shows and what a click on it does.

## prerequisites

- 794 (creates `Row`; changes `FileTree.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/FileTree.tsx`
- `web/editor/tree_rows.ts`
- `web/editor/tree_find.ts`
- `web/surface/input/attachment_chips.ts`
- `web/surface/context_menu.ts`
- `eslint-suppressions.json`, the entry of `web/editor/FileTree.tsx`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- ⌥-click on a file or a folder adds its chip and opens nothing; on a link it is a click like any other.
- A row of kind `error` has no click, no menu and no drag, and no `data-tree-row`.
- `data-tree-row`, `data-tree-kind`, `data-tree-depth`, `data-tree-at`, `data-tree-active`, `data-follow-mark`, `data-tree-name`, `data-tree-badge` and `data-tree-dot` stay as they are.
- A row is 16 px high and indented 12 px and 14 px for each depth.

## artifact contract

### Files created

- `web/editor/TreeRow.tsx`
- `scripts/baselines/entries/window-editor-tree.json` (setting)

### Files modified

- `web/editor/FileTree.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/TreeRow.tsx`**, the whole file:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// One row of the files tree: its name with the found letters lit, the count of matches below a
// closed folder, and a dot for a change. A file or a folder drags as a chip, and goes to the
// message by ⌥-click or right-click.

import * as React from "react";
import type { Row } from "./tree_rows";
import { openMenu } from "../surface/context_menu";
import {
  addFrom,
  addItem,
  dragChip,
  fileChip,
  folderChip,
} from "../surface/input/attachment_chips";
import type { Chip } from "../surface/input/input_draft";
import { ContextMenuOpenedSource, EditorChipAddedHow } from "../vocabulary/signals.gen";

export type ChangeDot = "dir" | "1";

const HEIGHT = 16;
const INDENT = 14;
const LEFT = 12;

function chipOf(row: Row): Chip | null {
  if (row.kind === "dir") return folderChip(row.rel);
  return row.kind === "file" ? fileChip(row.rel) : null;
}

function inkOf(row: Row, followed: boolean): string {
  if (row.kind === "error") return "#c26058";
  if (followed) return "#82a5c8";
  return row.kind === "dir" ? "#b9bec5" : "#9aa0a8";
}

const rowStyle = (row: Row, followed: boolean, lit: boolean): React.CSSProperties => ({
  height: HEIGHT,
  lineHeight: `${HEIGHT}px`,
  fontSize: 12,
  paddingLeft: LEFT + INDENT * row.depth,
  paddingRight: 8,
  whiteSpace: "nowrap",
  overflow: "hidden",
  display: "flex",
  alignItems: "center",
  color: inkOf(row, followed),
  cursor: row.kind === "error" ? "default" : "pointer",
  background: lit ? "#2e3138" : undefined,
});

function LitText({ text, hits }: { text: string; hits: number[] | null }): React.ReactElement {
  if (!hits) return <>{text}</>;
  return (
    <>
      {Array.from(text).map((letter, index) =>
        hits.includes(index) ? (
          <span key={index} style={{ color: "#e2e5e9", background: "rgba(130,165,200,.25)" }}>
            {letter}
          </span>
        ) : (
          letter
        ),
      )}
    </>
  );
}

function Name({ row, hits }: { row: Row; hits: number[] | null }): React.ReactElement {
  return (
    <span
      data-tree-name="1"
      style={{ minWidth: 0, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "pre" }}
    >
      {row.kind === "dir" ? (
        <>
          {row.open ? "▾" : "▸"} <LitText text={row.name} hits={hits} />/
        </>
      ) : (
        <LitText text={row.name} hits={hits} />
      )}
    </span>
  );
}

function Marks({
  rel,
  matchCount,
  dot,
}: {
  rel: string;
  matchCount: number;
  dot: ChangeDot | null;
}): React.ReactElement {
  return (
    <>
      {matchCount > 0 && (
        <span
          data-tree-badge={rel}
          title={`folder holds ${matchCount} matches`}
          style={{
            flex: "none",
            marginLeft: 6,
            padding: "0 4px",
            borderRadius: 6,
            background: "#2e3138",
            color: "#9aa0a8",
            fontSize: 9.5,
          }}
        >
          {matchCount}
        </span>
      )}
      {dot && (
        <span
          data-tree-dot={dot}
          style={{
            flex: "none",
            display: "inline-block",
            width: 5,
            height: 5,
            borderRadius: "50%",
            background: "#82a5c8",
            marginLeft: 6,
            verticalAlign: "middle",
          }}
        />
      )}
    </>
  );
}

export function TreeRow({
  paneId,
  row,
  hits,
  current,
  active,
  followed,
  matchCount,
  dot,
  onPick,
}: {
  paneId: number;
  row: Row;
  hits: number[] | null;
  current: boolean;
  active: boolean;
  followed: boolean;
  matchCount: number;
  dot: ChangeDot | null;
  onPick: () => void;
}): React.ReactElement {
  const chip = chipOf(row);
  const isError = row.kind === "error";
  const pick = (event: React.MouseEvent) => {
    if (event.altKey && chip) addFrom(paneId, chip, EditorChipAddedHow.ALT_CLICK);
    else onPick();
  };
  return (
    <div
      data-tree-row={isError ? undefined : row.rel}
      data-tree-kind={row.kind}
      data-tree-depth={String(row.depth)}
      onClick={isError ? undefined : pick}
      onContextMenu={
        chip
          ? (event) =>
              openMenu(event, ContextMenuOpenedSource.TREE, [addItem(paneId, chip)], paneId)
          : undefined
      }
      draggable={chip !== null}
      onDragStart={chip ? (event) => dragChip(event, chip) : undefined}
      data-tree-at={current ? "1" : undefined}
      data-tree-active={active ? "1" : "0"}
      data-follow-mark={followed ? "1" : undefined}
      title={row.rel}
      style={rowStyle(row, followed, current || active)}
    >
      <Name row={row} hits={hits} />
      <Marks rel={row.rel} matchCount={matchCount} dot={dot} />
    </div>
  );
}
```

**`web/editor/FileTree.tsx`**, the imports. Old:

```tsx
import { foldersAbove, listedRows, type Listing, type Row, type TreeEntry } from "./tree_rows";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import {
  ContextMenuOpenedSource,
  EditorChipAddedHow,
  EditorTreeFoundMode,
  Signal,
} from "../vocabulary/signals.gen";
import {
  addFrom,
  addItem,
  dragChip,
  fileChip,
  folderChip,
} from "../surface/input/attachment_chips";
import { openMenu } from "../surface/context_menu";
```

New:

```tsx
import { foldersAbove, listedRows, type Listing, type Row, type TreeEntry } from "./tree_rows";
import { TreeRow, type ChangeDot } from "./TreeRow";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { EditorTreeFoundMode, Signal } from "../vocabulary/signals.gen";
```

**`web/editor/FileTree.tsx`**: delete

```tsx
export const TREE_ROW = 16;
export const TREE_INDENT = 14;
export const TREE_LEFT = 12;

```

**`web/editor/FileTree.tsx`**, after `const drawn`. Old:

```tsx
  const dots = rows.filter(
    (r) => r.kind !== "dir" && r.kind !== "error" && changed.has(r.rel),
  ).length;
```

New:

```tsx
  const dotOf = (row: Row): ChangeDot | null => {
    if (row.kind === "dir") return changedDirs.has(row.rel) ? "dir" : null;
    return row.kind !== "error" && changed.has(row.rel) ? "1" : null;
  };
  const dots = rows.filter((row) => dotOf(row) === "1").length;
```

**`web/editor/FileTree.tsx`**, the function `lit`. Old:

```tsx
  const lit = (name: string): React.ReactNode => {
    const hits = find.on && find.query ? nameHits(name, find.query, find.fuzzy) : null;
    if (!hits) return name;
    return Array.from(name).map((c, k) =>
      hits.includes(k) ? (
        <span key={k} style={{ color: "#e2e5e9", background: "rgba(130,165,200,.25)" }}>
          {c}
        </span>
      ) : (
        c
      ),
    );
  };
```

New:

```tsx
  const hitsIn = (name: string) =>
    find.on && find.query ? nameHits(name, find.query, find.fuzzy) : null;
  const matchCountOf = (row: Row): number =>
    find.on && !filtering && row.kind === "dir" && !row.open ? matchesBelow(row.rel, matches) : 0;
  const pick = (row: Row) => {
    if (filtering) choose(row.rel);
    else if (row.kind === "dir") toggle(row.rel);
    else openFile(row.rel, paneId);
  };
```

**`web/editor/FileTree.tsx`**, in the markup: the whole of `{rows.map((r) => (` to its `))}`, the last child of the root element, becomes:

```tsx
      {rows.map((row) => (
        <TreeRow
          key={row.rel + (row.kind === "error" ? "#error" : "")}
          paneId={paneId}
          row={row}
          hits={hitsIn(row.name)}
          current={at >= 0 && order[at] === row.rel}
          active={row.rel === editor.getSnapshot().active}
          followed={following.has(row.rel)}
          matchCount={matchCountOf(row)}
          dot={dotOf(row)}
          onPick={() => pick(row)}
        />
      ))}
```

**`eslint-suppressions.json`**, in the entry of `web/editor/FileTree.tsx`. Old:

```json
    "complexity": {
      "count": 2
    },
    "id-length": {
      "count": 29
    },
```

New:

```json
    "complexity": {
      "count": 1
    },
    "id-length": {
      "count": 22
    },
```

**`scripts/baselines/entries/window-editor-tree.json`**, the whole file:

```json
{
  "file_size": {
    "substrate-ui/web/editor/FileTree.tsx": null
  }
}
```

Then `npx prettier --write web/editor/TreeRow.tsx web/editor/FileTree.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function TreeRow({" web/editor/TreeRow.tsx`
- `sh -c '! grep -nE "TREE_(ROW|INDENT|LEFT)|data-tree-(kind|badge|dot)=|openMenu|dragChip" web/editor/FileTree.tsx'`
- `sh -c 'test $(wc -l < web/editor/FileTree.tsx) -lt 500'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/TreeRow.tsx web/editor/FileTree.tsx` returns 0
- `npx prettier --check web/editor/TreeRow.tsx web/editor/FileTree.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/tree_find.spec.ts` returns 0

## observation contract

The window gates run at the close of the pass: `editor_tree` reads the rows, `editor_dots` and `editor_dots_repositories` the dots, `editor_tree_find` the lit letters and the badges, `editor_chips`, `editor_context_menu` and `editor_drag_chips` the chip, `editor_follow` the mark.

## done criteria

A row is drawn by `TreeRow`, and `FileTree.tsx` is under 500 lines.

## notes

- Existing parts used: `nameHits` and `matchesBelow` of `tree_find.ts`, the chips of `attachment_chips.ts`, `openMenu`.
- `TREE_ROW`, `TREE_INDENT` and `TREE_LEFT` were exported and read by no other file; they are the row's own (rule 7).
- With no result of the find, `matches` is empty and every count is 0, so the old test of `found` is not repeated.
- The settings do not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gates of the close.
- [x] At most two files modified, one concept.

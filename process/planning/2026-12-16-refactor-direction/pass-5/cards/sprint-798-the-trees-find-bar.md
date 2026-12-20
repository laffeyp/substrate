---
id: 798
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 798 — the tree's find bar

## scope

In substrate-ui, the bar of the files tree's find and the two lines it can show under it move from `FileTree` to the component `TreeFindBar` in `web/editor/TreeFindBar.tsx`. The description at the top of `FileTree.tsx` then says what the file holds and no history.

## prerequisites

- 797 (creates `TreeFind` and `Found`; changes `FileTree.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/FileTree.tsx`
- `web/editor/use_tree_find.ts`
- `eslint-suppressions.json`, the entry of `web/editor/FileTree.tsx`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The bar is drawn only while the find is open, above the rows, and its box is mounted before the effect that gives it the focus.
- `data-tree-find-input`, `data-tree-find-toggle`, `data-tree-find-close`, `data-tree-find-none` and `data-tree-find-cut` stay as they are.

## artifact contract

### Files created

- `web/editor/TreeFindBar.tsx`

### Files modified

- `web/editor/FileTree.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/TreeFindBar.tsx`**, the whole file:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The bar of the files tree's find: the name asked for, the fuzzy and filter switches and the
// close, with a line under it when nothing was found or the list was cut.

import * as React from "react";
import type { Found, TreeFind } from "./use_tree_find";

const NOTE: React.CSSProperties = { padding: "0 12px 4px", fontSize: 10, color: "#62676f" };

const controlStyle = (lit: boolean): React.CSSProperties => ({
  cursor: "pointer",
  color: lit ? "#e2e5e9" : "#62676f",
  userSelect: "none",
  fontSize: 10,
  flex: "none",
});

export function TreeFindBar({
  find,
  setFind,
  found,
  box,
  onKeys,
  onClose,
}: {
  find: TreeFind;
  setFind: React.Dispatch<React.SetStateAction<TreeFind>>;
  found: Found | null;
  box: React.RefObject<HTMLInputElement>;
  onKeys: (event: React.KeyboardEvent) => void;
  onClose: () => void;
}): React.ReactElement {
  return (
    <>
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 6,
          margin: "0 8px 4px",
          padding: "3px 7px",
          borderRadius: 4,
          background: "#212327",
          fontSize: 11,
        }}
      >
        <input
          ref={box}
          data-tree-find-input="1"
          value={find.query}
          placeholder="find in the tree"
          spellCheck={false}
          onChange={(event) => setFind((was) => ({ ...was, query: event.target.value }))}
          onKeyDown={onKeys}
          style={{
            flex: 1,
            minWidth: 0,
            background: "transparent",
            border: "none",
            outline: "none",
            color: "#e2e5e9",
            font: "inherit",
            fontSize: 11,
            padding: 0,
          }}
        />
        <span
          data-tree-find-toggle="fuzzy"
          data-on={find.fuzzy ? "1" : "0"}
          title="fuzzy match"
          onClick={() => setFind((was) => ({ ...was, fuzzy: !was.fuzzy }))}
          style={controlStyle(find.fuzzy)}
        >
          fuzzy
        </span>
        <span
          data-tree-find-toggle="filter"
          data-on={find.filter ? "1" : "0"}
          title="filter the tree to the matches (else highlight them)"
          onClick={() => setFind((was) => ({ ...was, filter: !was.filter }))}
          style={controlStyle(find.filter)}
        >
          filter
        </span>
        <span
          data-tree-find-close="1"
          title="close (Escape)"
          onClick={onClose}
          style={controlStyle(false)}
        >
          ×
        </span>
      </div>
      {found && !found.files.length && !found.folders.length && (
        <div data-tree-find-none="1" style={NOTE}>
          no matches
        </div>
      )}
      {found?.truncated && (
        <div data-tree-find-cut="1" style={NOTE}>
          the first {found.files.length} files only
        </div>
      )}
    </>
  );
}
```

**`web/editor/FileTree.tsx`**, the description at the top, which is every comment line after the copyright line. New:

```tsx
// The editor's files tree: the session's workspace one folder at a time, with a dot on each change
// and a mark on each file an edit is on its way to. ⌥⌘F opens a find by name above the rows, which
// either shows only the matches and the folders above them or lights the matches where they stand.
// The counts drawn go to the pane's store for EDITOR_DRAWN.
```

**`web/editor/FileTree.tsx`**, the imports. Old:

```tsx
import { filterRows, matchesBelow, nameHits } from "./tree_find";
```

New:

```tsx
import { TreeFindBar } from "./TreeFindBar";
import { filterRows, matchesBelow, nameHits } from "./tree_find";
```

**`web/editor/FileTree.tsx`**, in `FileTree`: delete the whole of `const toggleStyle`.

**`web/editor/FileTree.tsx`**, in the markup: the three children of the root element before `{rows.map((row) => (`, which begin `{find.on && (`, `{find.on && found && !found.files.length` and `{find.on && found?.truncated && (`, become:

```tsx
      {find.on && (
        <TreeFindBar
          find={find}
          setFind={setFind}
          found={found}
          box={findBox}
          onKeys={findKeys}
          onClose={closeFind}
        />
      )}
```

The file then has these imports, in this order:

```tsx
import * as React from "react";
import { editorFor } from "./editor_pane_state";
import { openFile } from "./tabs";
import { TreeFindBar } from "./TreeFindBar";
import { filterRows, matchesBelow, nameHits } from "./tree_find";
import { foldersAbove, listedRows, type Row } from "./tree_rows";
import { TreeRow, type ChangeDot } from "./TreeRow";
import { useTreeFind } from "./use_tree_find";
import { useTreeListings } from "./use_tree_listings";
```

**`eslint-suppressions.json`**, the entry of `web/editor/FileTree.tsx`. Old:

```json
    "complexity": {
      "count": 1
    },
    "id-length": {
      "count": 11
    },
```

New:

```json
    "id-length": {
      "count": 7
    },
```

Then `npx prettier --write web/editor/TreeFindBar.tsx web/editor/FileTree.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function TreeFindBar({" web/editor/TreeFindBar.tsx`
- `sh -c '! grep -nE "<input|data-tree-find-|toggleStyle|[Ss]print|RESEARCH|roadmap" web/editor/FileTree.tsx'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/TreeFindBar.tsx web/editor/FileTree.tsx` returns 0
- `npx prettier --check web/editor/TreeFindBar.tsx web/editor/FileTree.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/tree_find.spec.ts web/editor/__tests__/editor_pane_state.spec.ts` returns 0

## observation contract

The window gate `editor_tree_find` runs at the close of the pass: it types in the box, flips the two switches, reads `no matches` and the cut, and closes the bar.

## done criteria

`FileTree.tsx` holds the tree: which rows stand, and what a key or a click does to them.

## notes

- Existing parts used: the types `TreeFind` and `Found` of `use_tree_find.ts`.
- What the old description said of the requests stands at the top of `use_tree_listings.ts` and `use_tree_find.ts`; the sprints it named are history (rule 8).
- The setting does not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gate of the close.
- [x] At most two files modified, one concept.

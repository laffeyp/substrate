---
id: 794
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 794 — the tree as rows

## scope

In substrate-ui, the files tree's shapes and the walk that turns listings into rows move from `web/editor/FileTree.tsx` to `web/editor/tree_rows.ts`, which does no input or output: `TreeEntry`, `Listing`, `Row`, `foldersAbove` (today `parents`) and `listedRows` (today the closure `walk`). The unused second name of the shown pane's store, `const editor = shownEditor`, goes.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/FileTree.tsx`
- `web/editor/tree_find.ts`
- `eslint-suppressions.json`, the entry of `web/editor/FileTree.tsx`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The rows keep the server's order; `.git` is left out; a folder not yet read has no rows; a folder that cannot be listed has one, of kind `error`, at the depth of its entries.

## artifact contract

### Files created

- `web/editor/tree_rows.ts`

### Files modified

- `web/editor/FileTree.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/tree_rows.ts`**, the whole file:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The files tree as rows: each folder's entries in the order the server lists them, with the
// entries of an open folder under it. No I/O.

export interface TreeEntry {
  name: string;
  kind: "dir" | "file" | "link";
  size: number;
  modified: number;
}

export type Listing = { entries: TreeEntry[] } | { error: string };

export interface Row {
  rel: string;
  name: string;
  kind: TreeEntry["kind"] | "error";
  depth: number;
  open: boolean;
}

export const foldersAbove = (rel: string): string[] =>
  rel
    .split("/")
    .slice(0, -1)
    .map((_, index, folders) => folders.slice(0, index + 1).join("/"));

export function listedRows(
  listings: Record<string, Listing>,
  open: Record<string, boolean>,
  folder = "",
  depth = 0,
): Row[] {
  const listing = listings[folder];
  if (!listing) return [];
  if ("error" in listing) {
    const name = `cannot list: ${listing.error}`;
    return [{ rel: folder, name, kind: "error", depth, open: false }];
  }
  return listing.entries
    .filter((entry) => entry.name !== ".git")
    .flatMap((entry) => {
      const rel = folder ? `${folder}/${entry.name}` : entry.name;
      const isOpen = entry.kind === "dir" && !!open[rel];
      const row: Row = { rel, name: entry.name, kind: entry.kind, depth, open: isOpen };
      return isOpen ? [row, ...listedRows(listings, open, rel, depth + 1)] : [row];
    });
}
```

**`web/editor/FileTree.tsx`**, lines 29–32. Old:

```tsx
import { editor as shownEditor, editorFor } from "./editor_pane_state";
const editor = shownEditor;
import { openFile } from "./tabs";
import { filterRows, matchesBelow, nameHits } from "./tree_find";
```

New:

```tsx
import { editorFor } from "./editor_pane_state";
import { openFile } from "./tabs";
import { filterRows, matchesBelow, nameHits } from "./tree_find";
import { foldersAbove, listedRows, type Listing, type Row, type TreeEntry } from "./tree_rows";
```

**`web/editor/FileTree.tsx`**, lines 50–57: delete

```tsx
interface Entry {
  name: string;
  kind: "dir" | "file" | "link";
  size: number;
  modified: number;
}
type Listing = { entries: Entry[] } | { error: string };

```

**`web/editor/FileTree.tsx`**, lines 62–68: delete

```tsx
interface Row {
  rel: string;
  name: string;
  kind: Entry["kind"] | "error";
  depth: number;
  open: boolean;
}
```

**`web/editor/FileTree.tsx`**, lines 75–79: delete

```tsx
const parents = (rel: string) =>
  rel
    .split("/")
    .slice(0, -1)
    .map((_, n, a) => a.slice(0, n + 1).join("/"));
```

**`web/editor/FileTree.tsx`**, in `read`. Old:

```tsx
            ? ((await r.json()) as { entries: Entry[] })
```

New:

```tsx
            ? ((await r.json()) as { entries: TreeEntry[] })
```

**`web/editor/FileTree.tsx`**, in `readDiff`. Old:

```tsx
        setChangedDirs(new Set(d.files.flatMap((f) => parents(f.path)).filter(inRepo)));
```

New:

```tsx
        setChangedDirs(new Set(d.files.flatMap((f) => foldersAbove(f.path)).filter(inRepo)));
```

**`web/editor/FileTree.tsx`**, in `reveal`. Old:

```tsx
    const dirs = [...parents(rel), ...(isDir ? [rel] : [])];
```

New:

```tsx
    const dirs = [...foldersAbove(rel), ...(isDir ? [rel] : [])];
```

**`web/editor/FileTree.tsx`**, lines 216–233. Old:

```tsx
  const rows: Row[] = [];
  const walk = (rel: string, depth: number) => {
    const listing = listings[rel];
    if (!listing) return;
    if ("error" in listing) {
      rows.push({ rel, name: "cannot list: " + listing.error, kind: "error", depth, open: false });
      return;
    }
    for (const e of listing.entries) {
      if (e.name === ".git") continue;
      const child = rel ? rel + "/" + e.name : e.name;
      const isOpen = e.kind === "dir" && !!open[child];
      rows.push({ rel: child, name: e.name, kind: e.kind, depth, open: isOpen });
      if (isOpen) walk(child, depth + 1);
    }
  };
  if (filtering) rows.push(...filterRows(found!.files, found!.folders));
  else walk("", 0);
```

New:

```tsx
  const rows: Row[] = filtering
    ? filterRows(found.files, found.folders)
    : listedRows(listings, open);
```

**`eslint-suppressions.json`**, the entry of `web/editor/FileTree.tsx`. Old:

```json
    "@typescript-eslint/no-floating-promises": {
      "count": 3
    },
    "@typescript-eslint/no-unnecessary-type-assertion": {
      "count": 2
    },
    "@typescript-eslint/no-unused-vars": {
      "count": 1
    },
    "@typescript-eslint/unbound-method": {
      "count": 5
    },
    "complexity": {
      "count": 2
    },
    "id-length": {
      "count": 32
    },
```

New:

```json
    "@typescript-eslint/no-floating-promises": {
      "count": 3
    },
    "@typescript-eslint/unbound-method": {
      "count": 5
    },
    "complexity": {
      "count": 2
    },
    "id-length": {
      "count": 29
    },
```

Then `npx prettier --write web/editor/tree_rows.ts web/editor/FileTree.tsx`, and stage the files.

### Content assertions

- `grep -nE "^export (const foldersAbove|function listedRows)" web/editor/tree_rows.ts`
- `sh -c '! grep -nE "shownEditor|const (walk|parents)|interface (Entry|Row)" web/editor/FileTree.tsx'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/tree_rows.ts web/editor/FileTree.tsx` returns 0
- `npx prettier --check web/editor/tree_rows.ts web/editor/FileTree.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/tree_find.spec.ts` returns 0

## observation contract

The window gate `editor_tree` runs at the close of the pass: it compares the rows with the folder on disk, opens a folder, and reads a folder that cannot be listed.

## done criteria

The rows of the tree come from `listedRows`, a function of the listings and the open folders.

## notes

- Existing parts used: `filterRows` of `tree_find.ts`, whose `FindRow` is a `Row`.
- `filtering` holds `!!found`, so TypeScript knows `found` in its branch; ESLint reported the two `found!` as unnecessary.
- The size baseline does not change: the file is about 28 lines shorter, within the check's slack of 50.
- The setting does not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gate of the close.
- [x] At most two files modified, one concept.

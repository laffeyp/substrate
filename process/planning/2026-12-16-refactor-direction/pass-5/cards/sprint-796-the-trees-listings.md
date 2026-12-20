---
id: 796
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 796 — the tree's listings

## scope

In substrate-ui, what the files tree reads from the server moves from `FileTree` to the hook `useTreeListings` in `web/editor/use_tree_listings.ts`: each folder's entries, the files and folders that changed, and the watch that reads both again.

## prerequisites

- 795 (changes `FileTree.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/FileTree.tsx`
- `web/editor/tree_rows.ts`
- `web/transport/daemon_requests.ts`
- `eslint-suppressions.json`, the entry of `web/editor/FileTree.tsx`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The first effect reads the top folder and then the diff; the second opens the watch. Both stand where they stand today: after the subscription to `treeFindFocus` and before the find's effects.
- A folder is read once, and again only on a watch message, which reads every folder read so far and then the diff.
- A folder that cannot be read keeps the server's status and reason as its listing; a diff that cannot be read marks nothing.
- Only a folder inside a repository is marked as holding a change; a deleted file marks its folders and not itself.

## artifact contract

### Files created

- `web/editor/use_tree_listings.ts`

### Files modified

- `web/editor/FileTree.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/use_tree_listings.ts`**, the whole file:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// What the files tree reads from the server: each folder's entries when it is first asked for, the
// files and folders changed against the base, and all of it again when the watch says a file
// changed.

import * as React from "react";
import { foldersAbove, type Listing, type TreeEntry } from "./tree_rows";
import { daemonEvents, daemonFetch } from "../transport/daemon_requests";

interface Diff {
  files: { path: string; status: string }[];
  repos?: string[];
}

const NO_DIFF: Diff = { files: [], repos: [] };

async function listingOf(response: Response): Promise<Listing> {
  if (response.ok) return (await response.json()) as { entries: TreeEntry[] };
  const refused = (await response.json().catch(() => ({ error: "" }))) as { error?: string };
  return { error: `${response.status} ${refused.error ?? ""}`.trim() };
}

const changedFiles = (diff: Diff): Set<string> =>
  new Set(diff.files.filter((file) => file.status !== "D").map((file) => file.path));

function changedFolders(diff: Diff): Set<string> {
  const repositories = diff.repos ?? [""];
  const isInRepository = (folder: string) =>
    repositories.some(
      (repository) =>
        repository === "" || folder === repository || folder.startsWith(`${repository}/`),
    );
  return new Set(diff.files.flatMap((file) => foldersAbove(file.path)).filter(isInRepository));
}

export function useTreeListings(sessionId: string): {
  listings: Record<string, Listing>;
  changed: Set<string>;
  changedDirs: Set<string>;
  read: (folder: string) => void;
} {
  const sessionPath = `/api/session/${encodeURIComponent(sessionId)}`;
  const [listings, setListings] = React.useState<Record<string, Listing>>({});
  const [changed, setChanged] = React.useState<Set<string>>(new Set());
  const [changedDirs, setChangedDirs] = React.useState<Set<string>>(new Set());
  const asked = React.useRef(new Set<string>());

  const readListing = React.useCallback(
    (folder: string) => {
      void daemonFetch(`${sessionPath}/files?dir=${encodeURIComponent(folder)}`)
        .then(listingOf)
        .catch((error: unknown) => ({ error: String(error) }))
        .then((listing) => setListings((was) => ({ ...was, [folder]: listing })));
    },
    [sessionPath],
  );

  const read = React.useCallback(
    (folder: string) => {
      if (asked.current.has(folder)) return;
      asked.current.add(folder);
      readListing(folder);
    },
    [readListing],
  );

  const readDiff = React.useCallback(() => {
    void daemonFetch(`${sessionPath}/diff`)
      .then((response) => (response.ok ? (response.json() as Promise<Diff>) : NO_DIFF))
      .catch(() => NO_DIFF)
      .then((diff) => {
        setChanged(changedFiles(diff));
        setChangedDirs(changedFolders(diff));
      });
  }, [sessionPath]);

  React.useEffect(() => {
    read("");
    readDiff();
  }, [read, readDiff]);

  React.useEffect(() => {
    const changes = daemonEvents(`${sessionPath}/files/watch`);
    changes.onmessage = () => {
      for (const folder of Array.from(asked.current)) readListing(folder);
      readDiff();
    };
    return () => changes.close();
  }, [sessionPath, readListing, readDiff]);

  return { listings, changed, changedDirs, read };
}
```

**`web/editor/FileTree.tsx`**, the imports. Old:

```tsx
import { foldersAbove, listedRows, type Listing, type Row, type TreeEntry } from "./tree_rows";
import { TreeRow, type ChangeDot } from "./TreeRow";
```

New:

```tsx
import { foldersAbove, listedRows, type Row } from "./tree_rows";
import { TreeRow, type ChangeDot } from "./TreeRow";
import { useTreeListings } from "./use_tree_listings";
```

Old:

```tsx
import { daemonEvents, daemonFetch } from "../transport/daemon_requests";
```

New:

```tsx
import { daemonFetch } from "../transport/daemon_requests";
```

**`web/editor/FileTree.tsx`**, in `FileTree`: delete these four lines, the first before `const [open, setOpen]`, the others after it:

```tsx
  const [listings, setListings] = React.useState<Record<string, Listing>>({});
```

```tsx
  const [changed, setChanged] = React.useState<Set<string>>(new Set());
  const [changedDirs, setChangedDirs] = React.useState<Set<string>>(new Set());
  const asked = React.useRef(new Set<string>());
```

**`web/editor/FileTree.tsx`**, in `FileTree`: replace everything from `const read = React.useCallback(` to the end of the effect that opens the watch, whose last line is `}, [sessionId, read, readDiff]);`, with:

```tsx
  const { listings, changed, changedDirs, read } = useTreeListings(sessionId);
```

It stands directly after the subscription `const findFocus = React.useSyncExternalStore(…);` and before the effect of `findFocus`.

**`eslint-suppressions.json`**, in the entry of `web/editor/FileTree.tsx`. Old:

```json
    "@typescript-eslint/no-floating-promises": {
      "count": 3
    },
```

New:

```json
    "@typescript-eslint/no-floating-promises": {
      "count": 1
    },
```

Old:

```json
    "id-length": {
      "count": 22
    },
```

New:

```json
    "id-length": {
      "count": 15
    },
```

Then `npx prettier --write web/editor/use_tree_listings.ts web/editor/FileTree.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function useTreeListings(" web/editor/use_tree_listings.ts`
- `sh -c '! grep -nE "daemonEvents|readDiff|setListings|asked" web/editor/FileTree.tsx'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/use_tree_listings.ts web/editor/FileTree.tsx` returns 0
- `npx prettier --check web/editor/use_tree_listings.ts web/editor/FileTree.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/tree_find.spec.ts` returns 0

## observation contract

The window gates run at the close of the pass: `editor_tree` reads folders and sees a new file arrive, `editor_dots` and `editor_dots_repositories` read the marks, `write_rate` counts the tree's requests while a session writes.

## done criteria

`FileTree` asks `useTreeListings` for what the server says, and opens no stream of its own.

## notes

- Existing parts used: `foldersAbove` and the types of `tree_rows.ts`, `daemonFetch`, `daemonEvents`.
- `read(folder, again)` had a boolean that chose between two jobs; it is `read`, once for each folder, and `readListing`, every time (rule 14). The requests and their order do not change.
- The two chains that nobody waits for say so with `void`; each ends in a `catch` before its last step, as today.
- The setting does not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gates of the close.
- [x] At most two files modified, one concept.

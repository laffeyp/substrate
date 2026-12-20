---
id: 797
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 797 — the tree's find

## scope

In substrate-ui, the state and the effects of the files tree's find by name move from `FileTree` to the hook `useTreeFind` in `web/editor/use_tree_find.ts`: whether it is open and what it asks, the request once typing pauses, what was found, the match stepped to, the focus of its box and EDITOR_TREE_FOUND. `FileTree` keeps what a step or a choice does to the tree.

## prerequisites

- 796 (changes `FileTree.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/FileTree.tsx`
- `web/editor/use_tree_listings.ts`
- `web/transport/daemon_requests.ts`
- `eslint-suppressions.json`, the entries of `web/editor/`

## signal contract

### Emits

- none — behavior-preserving (EDITOR_TREE_FOUND is emitted from its new module with the same payload)

### Consumes

- the files under `context_files`

### Invariants

- The four effects keep their order, after the listings' two and before the one that writes the drawn counts: open, focus, ask, emit.
- `FileTree` keeps the subscription to `treeFindFocus` above the listings, and hands its value to the hook, so the subscription is made first, as today.
- An answer that comes after the query changed, or after the find closed, changes nothing.

## artifact contract

### Files created

- `web/editor/use_tree_find.ts`

### Files modified

- `web/editor/FileTree.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/use_tree_find.ts`**, the whole file:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The files tree's find by name: what it asks, what the server found over the whole workspace, and
// the match stepped to. Each result drawn is one EDITOR_TREE_FOUND.

import * as React from "react";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { daemonFetch } from "../transport/daemon_requests";
import { EditorTreeFoundMode, Signal } from "../vocabulary/signals.gen";

export interface TreeFind {
  on: boolean;
  query: string;
  fuzzy: boolean;
  filter: boolean;
}

export interface Found {
  files: string[];
  folders: string[];
  truncated: boolean;
}

const SETTLE_MS = 150;

export function useTreeFind(
  sessionId: string,
  paneId: number,
  focusAsked: number,
): {
  find: TreeFind;
  setFind: React.Dispatch<React.SetStateAction<TreeFind>>;
  found: Found | null;
  matches: string[];
  at: number;
  setAt: (match: number) => void;
  box: React.RefObject<HTMLInputElement>;
  close: () => void;
} {
  const [find, setFind] = React.useState<TreeFind>({
    on: false,
    query: "",
    fuzzy: true,
    filter: true,
  });
  const [found, setFound] = React.useState<Found | null>(null);
  const [at, setAt] = React.useState(-1);
  const box = React.useRef<HTMLInputElement>(null);

  React.useEffect(() => {
    if (!focusAsked) return;
    setFind((was) => ({ ...was, on: true }));
  }, [focusAsked]);
  React.useEffect(() => {
    if (find.on && focusAsked) {
      box.current?.focus();
      box.current?.select();
    }
  }, [find.on, focusAsked]);
  React.useEffect(() => {
    if (!find.on || !find.query) {
      setFound(null);
      setAt(-1);
      return;
    }
    let live = true;
    const timer = window.setTimeout(() => {
      void daemonFetch(
        `/api/session/${encodeURIComponent(sessionId)}/files/find?q=${encodeURIComponent(find.query)}&fuzzy=${find.fuzzy ? "1" : "0"}`,
      )
        .then((response) => (response.ok ? (response.json() as Promise<Found>) : null))
        .catch(() => null)
        .then((answer) => {
          if (live && answer) {
            setFound(answer);
            setAt(-1);
          }
        });
    }, SETTLE_MS);
    return () => {
      live = false;
      window.clearTimeout(timer);
    };
  }, [find.on, find.query, find.fuzzy, sessionId]);
  React.useEffect(() => {
    if (find.on && found)
      emitSignal(
        Signal.EDITOR_TREE_FOUND,
        {
          mode: find.filter ? EditorTreeFoundMode.FILTER : EditorTreeFoundMode.HIGHLIGHT,
          fuzzy: find.fuzzy,
          files: found.files.length,
          folders: found.folders.length,
        },
        { pane_id: paneId },
      );
  }, [found, find.filter]);

  const matches = React.useMemo(
    () => (found ? [...found.folders, ...found.files].sort() : []),
    [found],
  );
  const close = () => {
    setFind((was) => ({ ...was, on: false }));
    setFound(null);
    setAt(-1);
  };

  return { find, setFind, found, matches, at, setAt, box, close };
}
```

**`web/editor/FileTree.tsx`**, the imports. Old:

```tsx
import { useTreeListings } from "./use_tree_listings";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { EditorTreeFoundMode, Signal } from "../vocabulary/signals.gen";
import { daemonFetch } from "../transport/daemon_requests";
```

New:

```tsx
import { useTreeFind } from "./use_tree_find";
import { useTreeListings } from "./use_tree_listings";
```

**`web/editor/FileTree.tsx`**: delete `interface Found` and the line `const FIND_SETTLE_MS = 150;`.

**`web/editor/FileTree.tsx`**, in `FileTree`. Old:

```tsx
  const [find, setFind] = React.useState<{
    on: boolean;
    query: string;
    fuzzy: boolean;
    filter: boolean;
  }>({ on: false, query: "", fuzzy: true, filter: true });
  const [found, setFound] = React.useState<Found | null>(null);
  const [at, setAt] = React.useState(-1);
  const findBox = React.useRef<HTMLInputElement>(null);
  const treeRoot = React.useRef<HTMLDivElement>(null);
```

New:

```tsx
  const treeRoot = React.useRef<HTMLDivElement>(null);
```

**`web/editor/FileTree.tsx`**, in `FileTree`: replace everything after the line `const { listings, changed, changedDirs, read } = useTreeListings(sessionId);`, from the effect that begins

```tsx
  React.useEffect(() => {
    if (!findFocus) return;
```

to the end of `const matches = React.useMemo(…);`, with:

```tsx
  const {
    find,
    setFind,
    found,
    matches,
    at,
    setAt,
    box: findBox,
    close,
  } = useTreeFind(sessionId, paneId, findFocus);
```

`const filtering = find.on && !!found && find.filter;` follows directly.

**`web/editor/FileTree.tsx`**, the function `closeFind`. Old:

```tsx
  const closeFind = () => {
    setFind((f) => ({ ...f, on: false }));
    setFound(null);
    setAt(-1);
    treeRoot.current?.focus();
  };
```

New:

```tsx
  const closeFind = () => {
    close();
    treeRoot.current?.focus();
  };
```

**`eslint-suppressions.json`**, the entry of `web/editor/FileTree.tsx`. Old:

```json
    "@typescript-eslint/no-floating-promises": {
      "count": 1
    },
    "@typescript-eslint/unbound-method": {
      "count": 5
    },
    "complexity": {
      "count": 1
    },
    "id-length": {
      "count": 15
    },
    "react-hooks/exhaustive-deps": {
      "count": 4
    }
  },
```

New:

```json
    "@typescript-eslint/unbound-method": {
      "count": 5
    },
    "complexity": {
      "count": 1
    },
    "id-length": {
      "count": 11
    },
    "react-hooks/exhaustive-deps": {
      "count": 3
    }
  },
```

and a new entry directly before `"web/editor/use_workspace_search.ts": {`, or, when card 789 is not built, directly before `"web/instrumentation/signal_emitter.ts": {`:

```json
  "web/editor/use_tree_find.ts": {
    "react-hooks/exhaustive-deps": {
      "count": 1
    }
  },
```

Then `npx prettier --write web/editor/use_tree_find.ts web/editor/FileTree.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function useTreeFind(" web/editor/use_tree_find.ts`
- `sh -c '! grep -nE "daemonFetch|emitSignal|setFound|FIND_SETTLE_MS" web/editor/FileTree.tsx'`
- `python3 -c "import json; json.load(open('eslint-suppressions.json'))"`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npm run --silent signals` returns 0
- `npx eslint web/editor/use_tree_find.ts web/editor/FileTree.tsx` returns 0
- `npx prettier --check web/editor/use_tree_find.ts web/editor/FileTree.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/tree_find.spec.ts` returns 0

## observation contract

The window gate `editor_tree_find` runs at the close of the pass: it opens the find, types, switches fuzzy and filter, steps, chooses and closes, and compares what is drawn with EDITOR_TREE_FOUND.

## done criteria

`FileTree` asks `useTreeFind` for what was found, and sends no request of its own.

## notes

- Existing parts used: `daemonFetch`.
- `tree_find.ts` beside it holds the find's pure functions; the hook asks, they match and filter.
- The dependency finding moves with its effect: a longer list would emit EDITOR_TREE_FOUND when the fuzzy switch turns, before its answer comes.
- The setting does not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no new tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gate of the close.
- [x] At most two files modified, one concept.

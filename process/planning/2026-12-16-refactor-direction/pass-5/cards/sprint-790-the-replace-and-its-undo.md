---
id: 790
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 790 — the replace and its undo

## scope

In substrate-ui, the replace over the workspace and the undo of the last one move from `SearchTab` to the hook `useSearchReplace` in `web/editor/use_search_replace.ts`. The write of one file, which the replace and the undo each spelled out, is written once, as `writeFile`.

## prerequisites

- 789 (creates `searchQuery`; changes `WorkspaceSearch.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/WorkspaceSearch.tsx`
- `web/editor/use_workspace_search.ts`
- `web/app/editor/buffers.ts`
- `eslint-suppressions.json`, the entry of `web/editor/WorkspaceSearch.tsx`

## signal contract

### Emits

- none — behavior-preserving (EDITOR_SEARCH_REPLACED and EDITOR_SEARCH_REPLACE_UNDONE are emitted from their new module with the same payloads)

### Consumes

- the files under `context_files`

### Invariants

- The files are written one after another, in the server's order. A buffer is written through `writeBuffer`, every other file by PUT with the hash it was read at.
- An answer of 409 counts as refused; any other failure counts as nothing.
- The undo puts a buffer back unsaved; a buffer that is gone is written to disk without a hash, and a file with the hash its replace gave it.
- The order at the end stays: what can be undone, the signal, not busy, then the search again.

## artifact contract

### Files created

- `web/editor/use_search_replace.ts`

### Files modified

- `web/editor/WorkspaceSearch.tsx`
- `eslint-suppressions.json`, `scripts/baselines/entries/window-editor-search.json` (settings)

### Edits

**`web/editor/use_search_replace.ts`**, the whole file:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The replace over the workspace search, and the undo of the last one. POST …/search/replace works
// out each file's new text; each is written with the hash it was read at, or through its unsaved
// buffer, and a file changed since is refused.

import * as React from "react";
import { editorFor, type EditorState } from "./editor_pane_state";
import { searchQuery } from "./use_workspace_search";
import { putBuffer, unsavedBuffers, writeBuffer } from "../app/editor/buffers";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { daemonFetch } from "../transport/daemon_requests";
import { EditorSearchReplacedScope, Signal } from "../vocabulary/signals.gen";

const REFUSED = 409;

export interface ReplaceTarget {
  path: string;
  line?: number;
  index?: number;
}

interface PlannedFile {
  path: string;
  text: string;
  before: string;
  sha256: string;
  replaced: number;
  buffer: boolean;
}

interface ReplacedFile {
  path: string;
  before: string;
  buffer: boolean;
  sha: string | null;
}

export interface Replaced {
  files: ReplacedFile[];
  count: number;
}

const pathOf = (sessionId: string): string => `/api/session/${encodeURIComponent(sessionId)}`;

const isWritten = (status: number): boolean => status >= 200 && status < 300;

function scopeOf(target: ReplaceTarget | undefined): EditorSearchReplacedScope {
  if (!target) return EditorSearchReplacedScope.ALL;
  return target.index === undefined
    ? EditorSearchReplacedScope.FILE
    : EditorSearchReplacedScope.ONE;
}

function writeFile(
  sessionId: string,
  path: string,
  text: string,
  base: string | null,
): Promise<Response | null> {
  return daemonFetch(`${pathOf(sessionId)}/file?path=${encodeURIComponent(path)}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, view: "editor", ...(base ? { base_sha256: base } : {}) }),
  }).catch(() => null);
}

async function planReplace(
  sessionId: string,
  fields: EditorState["search"],
  target: ReplaceTarget | undefined,
): Promise<PlannedFile[]> {
  const response = await daemonFetch(`${pathOf(sessionId)}/search/replace`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      ...searchQuery(fields),
      replace: fields.replace,
      buffers: unsavedBuffers(sessionId),
      ...target,
    }),
  }).catch(() => null);
  if (!response?.ok) return [];
  return ((await response.json()) as { files: PlannedFile[] }).files;
}

async function writePlanned(
  sessionId: string,
  file: PlannedFile,
): Promise<{ status: number; sha: string | null }> {
  if (file.buffer)
    return { status: await writeBuffer(sessionId, file.path, file.text), sha: null };
  const response = await writeFile(sessionId, file.path, file.text, file.sha256);
  if (!response) return { status: 0, sha: null };
  if (!response.ok) return { status: response.status, sha: null };
  return {
    status: response.status,
    sha: ((await response.json()) as { sha256: string }).sha256,
  };
}

export function useSearchReplace(
  sessionId: string,
  paneId: number,
  hasResult: boolean,
  searchAgain: () => Promise<void>,
): {
  busy: boolean;
  done: Replaced | null;
  replace: (target?: ReplaceTarget) => Promise<void>;
  undoReplace: () => Promise<void>;
} {
  const editor = editorFor(paneId);
  const [busy, setBusy] = React.useState(false);
  const [done, setDone] = React.useState<Replaced | null>(null);

  const replace = async (target?: ReplaceTarget) => {
    const now = editor.getSnapshot().search;
    if (!hasResult || busy || !now.query) return;
    setBusy(true);
    let refused = 0;
    let count = 0;
    const replaced: ReplacedFile[] = [];
    for (const file of await planReplace(sessionId, now, target)) {
      const { status, sha } = await writePlanned(sessionId, file);
      if (isWritten(status)) {
        count += file.replaced;
        replaced.push({ path: file.path, before: file.before, buffer: file.buffer, sha });
      } else if (status === REFUSED) refused++;
    }
    setDone(replaced.length ? { files: replaced, count } : null);
    emitSignal(
      Signal.EDITOR_SEARCH_REPLACED,
      {
        scope: scopeOf(target),
        files: replaced.length,
        count,
        refused,
        buffers: replaced.filter((file) => file.buffer).length,
      },
      { pane_id: paneId },
    );
    setBusy(false);
    await searchAgain();
  };

  const undoReplace = async () => {
    if (!done || busy) return;
    setBusy(true);
    let files = 0;
    let refused = 0;
    for (const file of done.files) {
      if (file.buffer && putBuffer(sessionId, file.path, file.before)) {
        files++;
        continue;
      }
      const response = await writeFile(sessionId, file.path, file.before, file.sha);
      if (response?.ok) files++;
      else if (response?.status === REFUSED) refused++;
    }
    setDone(null);
    emitSignal(Signal.EDITOR_SEARCH_REPLACE_UNDONE, { files, refused }, { pane_id: paneId });
    setBusy(false);
    await searchAgain();
  };

  return { busy, done, replace, undoReplace };
}
```

**`web/editor/WorkspaceSearch.tsx`**, the imports. Old:

```tsx
import { searchQuery, useWorkspaceSearch } from "./use_workspace_search";
```

New:

```tsx
import { useSearchReplace } from "./use_search_replace";
import { useWorkspaceSearch } from "./use_workspace_search";
```

Delete these three lines:

```tsx
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { putBuffer, unsavedBuffers, writeBuffer } from "../app/editor/buffers";
import { daemonFetch } from "../transport/daemon_requests";
```

Old:

```tsx
import {
  ContextMenuOpenedSource,
  EditorColumnFoldedCause,
  EditorFileOpenedHow,
  EditorSearchReplacedScope,
  Signal,
} from "../vocabulary/signals.gen";
```

New:

```tsx
import {
  ContextMenuOpenedSource,
  EditorColumnFoldedCause,
  EditorFileOpenedHow,
} from "../vocabulary/signals.gen";
```

**`web/editor/WorkspaceSearch.tsx`**: delete the types `Target` and `Done`, from `type Target = {` to the `};` that ends `Done`, and the blank line after them.

**`web/editor/WorkspaceSearch.tsx`**, in `SearchTab`. Old:

```tsx
  const [shut, setShut] = React.useState<Set<string>>(new Set());
  const [busy, setBusy] = React.useState(false);
  const [done, setDone] = React.useState<Done | null>(null);
  const queryBox = React.useRef<HTMLInputElement>(null);
  const sid = encodeURIComponent(sessionId);
```

New:

```tsx
  const { busy, done, replace, undoReplace } = useSearchReplace(sessionId, paneId, !!result, run);
  const [shut, setShut] = React.useState<Set<string>>(new Set());
  const queryBox = React.useRef<HTMLInputElement>(null);
```

**`web/editor/WorkspaceSearch.tsx`**, in `SearchTab`: delete the whole functions `replace` and `undoReplace`, from `const replace = async (target?: Target) => {` to the `};` directly before `const keys = (e: React.KeyboardEvent) => {`.

**`eslint-suppressions.json`**, in the entry of `web/editor/WorkspaceSearch.tsx`. Old:

```json
    "complexity": {
      "count": 3
    },
    "id-length": {
      "count": 33
    }
```

New:

```json
    "complexity": {
      "count": 1
    },
    "id-length": {
      "count": 30
    }
```

**`scripts/baselines/entries/window-editor-search.json`**, the whole file:

```json
{
  "file_size": {
    "substrate-ui/web/editor/WorkspaceSearch.tsx": 555
  },
  "names": {
    "substrate-ui/web/editor/WorkspaceSearch.tsx": 1
  }
}
```

Then `npx prettier --write web/editor/use_search_replace.ts web/editor/WorkspaceSearch.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function useSearchReplace(" web/editor/use_search_replace.ts`
- `sh -c '! grep -nE "daemonFetch|emitSignal|writeBuffer|base_sha256" web/editor/WorkspaceSearch.tsx'`
- `grep -n "useSearchReplace(sessionId, paneId, !!result, run)" web/editor/WorkspaceSearch.tsx`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npm run --silent signals` returns 0
- `npx eslint web/editor/use_search_replace.ts web/editor/WorkspaceSearch.tsx` returns 0
- `npx prettier --check web/editor/use_search_replace.ts web/editor/WorkspaceSearch.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/search_rows.spec.ts web/editor/__tests__/editor_pane_state.spec.ts` returns 0

## observation contract

The window gate `editor_search` runs at the close of the pass: it replaces one match, a file's matches and all of them, has a changed file refused, replaces in an unsaved buffer and undoes the replace, and compares the files on disk with EDITOR_SEARCH_REPLACED and EDITOR_SEARCH_REPLACE_UNDONE.

## done criteria

`SearchTab` asks `useSearchReplace` to replace and to undo, and writes no file.

## notes

- Existing parts used: `writeBuffer`, `putBuffer` and `unsavedBuffers` of `buffers.ts`, `searchQuery` of card 789, `daemonFetch`.
- The counts of files and buffers are read from the list of what was replaced, not kept beside it (rule 16).
- The hash of a planned file comes from the server and is never empty, so leaving out an empty one, as the undo does, changes no request of the replace.
- The hooks of this module have no effect, so no effect changes its order.
- The settings do not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no new tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gate of the close.
- [x] At most two files modified, one concept.

---
id: 789
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 789 — the search as it runs

## scope

In substrate-ui, the state and the effects that run the workspace search move from `SearchTab` to the hook `useWorkspaceSearch` in `web/editor/use_workspace_search.ts`: the request, its result or refusal, the row stepped to, and the three reasons to run again (the query settled, a buffer edited, a file changed on disk). The six fields of a search request become one function, `searchQuery`, which the replace uses too.

## prerequisites

- 788 (changes `WorkspaceSearch.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/WorkspaceSearch.tsx`
- `web/editor/editor_pane_state.ts`
- `web/editor/search_rows.ts`
- `web/app/editor/buffers.ts`
- `web/transport/daemon_requests.ts`
- `eslint-suppressions.json`, the entries of `web/editor/`

## signal contract

### Emits

- none — behavior-preserving (EDITOR_SEARCH_QUERIED is emitted from its new module with the same payload)

### Consumes

- the files under `context_files`

### Invariants

- The effects keep their order: the mount mark, the settled query, the edited buffer, the watched files, then the focus of the query box, which stays in `SearchTab`.
- A search whose answer comes after a later one was asked, or after the tab is gone, changes nothing. A refusal clears the result before its text is read.
- The request's fields keep their order: `q`, `regex`, `case`, `word`, `include`, `exclude`, `buffers`.
- Each of the three reasons waits 200 ms and starts again at each new one. A change on disk with no query runs nothing.

## artifact contract

### Files created

- `web/editor/use_workspace_search.ts`
- `scripts/baselines/entries/window-editor-search.json` (setting)

### Files modified

- `web/editor/WorkspaceSearch.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/use_workspace_search.ts`**, the whole file:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The search of a session's workspace as it runs. POST …/search finds the matches once the query
// settles, and again when a buffer is edited or a file changes on disk; the unsaved buffers go with
// each request and are searched in place of their files.

import * as React from "react";
import { editorFor, type EditorState } from "./editor_pane_state";
import type { SearchResult } from "./search_rows";
import { onBufferEdit, unsavedBuffers } from "../app/editor/buffers";
import { emit as emitSignal } from "../instrumentation/signal_emitter";
import { daemonEvents, daemonFetch } from "../transport/daemon_requests";
import { Signal } from "../vocabulary/signals.gen";

type SearchFields = EditorState["search"];

const SETTLE_MS = 200;

export const searchQuery = (fields: SearchFields) => ({
  q: fields.query,
  regex: fields.regexp,
  case: fields.caseSensitive,
  word: fields.word,
  include: fields.include,
  exclude: fields.exclude,
});

async function refusalOf(response: Response): Promise<string> {
  const refused = (await response.json().catch(() => ({}))) as { error?: string };
  return refused.error || `search refused (${response.status})`;
}

export function useWorkspaceSearch(
  sessionId: string,
  paneId: number,
  fields: SearchFields,
): {
  result: SearchResult | null;
  error: string | null;
  at: number;
  setAt: (row: number) => void;
  run: () => Promise<void>;
} {
  const editor = editorFor(paneId);
  const sessionPath = `/api/session/${encodeURIComponent(sessionId)}`;
  const [result, setResult] = React.useState<SearchResult | null>(null);
  const [error, setError] = React.useState<string | null>(null);
  const [at, setAt] = React.useState(-1);
  const asked = React.useRef(0);
  const live = React.useRef(true);
  React.useLayoutEffect(() => {
    live.current = true;
    return () => {
      live.current = false;
    };
  }, []);

  const run = React.useCallback(async () => {
    const now = editor.getSnapshot().search;
    const turn = ++asked.current;
    if (!now.query) {
      setResult(null);
      setError(null);
      setAt(-1);
      return;
    }
    const response = await daemonFetch(`${sessionPath}/search`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...searchQuery(now), buffers: unsavedBuffers(sessionId) }),
    }).catch(() => null);
    if (turn !== asked.current || !response) return;
    if (!response.ok) {
      setResult(null);
      setAt(-1);
      setError(await refusalOf(response));
      return;
    }
    const found = (await response.json()) as SearchResult;
    if (turn !== asked.current || !live.current) return;
    setError(null);
    setResult(found);
    setAt(-1);
    emitSignal(
      Signal.EDITOR_SEARCH_QUERIED,
      {
        regex: now.regexp,
        word: now.word,
        result_file_count: found.files.length,
        result_match_count: found.matches,
        name_count: found.names.length,
      },
      { pane_id: paneId },
    );
  }, [sessionPath, sessionId, paneId]);

  React.useEffect(() => {
    const timer = window.setTimeout(() => void run(), SETTLE_MS);
    return () => window.clearTimeout(timer);
  }, [
    fields.query,
    fields.caseSensitive,
    fields.regexp,
    fields.word,
    fields.include,
    fields.exclude,
    run,
  ]);
  React.useEffect(() => {
    let timer: number | undefined;
    const stopListening = onBufferEdit(() => {
      window.clearTimeout(timer);
      timer = window.setTimeout(() => void run(), SETTLE_MS);
    });
    return () => {
      stopListening();
      window.clearTimeout(timer);
    };
  }, [run]);
  React.useEffect(() => {
    let timer: number | undefined;
    const changes = daemonEvents(`${sessionPath}/files/watch`);
    changes.onmessage = () => {
      if (!editor.getSnapshot().search.query) return;
      window.clearTimeout(timer);
      timer = window.setTimeout(() => void run(), SETTLE_MS);
    };
    return () => {
      changes.close();
      window.clearTimeout(timer);
    };
  }, [sessionPath, run]);

  return { result, error, at, setAt, run };
}
```

**`web/editor/WorkspaceSearch.tsx`**, the imports. Old:

```tsx
import { nameParts, searchRows, type SearchName, type SearchResult } from "./search_rows";
```

New:

```tsx
import { nameParts, searchRows, type SearchName } from "./search_rows";
import { searchQuery, useWorkspaceSearch } from "./use_workspace_search";
```

Old:

```tsx
import { onBufferEdit, putBuffer, unsavedBuffers, writeBuffer } from "../app/editor/buffers";
```

New:

```tsx
import { putBuffer, unsavedBuffers, writeBuffer } from "../app/editor/buffers";
```

Old:

```tsx
import { daemonEvents, daemonFetch } from "../transport/daemon_requests";
```

New:

```tsx
import { daemonFetch } from "../transport/daemon_requests";
```

**`web/editor/WorkspaceSearch.tsx`**: delete the line `const SETTLE_MS = 200;`.

**`web/editor/WorkspaceSearch.tsx`**, in `SearchTab`. Old:

```tsx
  const spec = st.search;
  const [result, setResult] = React.useState<SearchResult | null>(null);
  const [error, setError] = React.useState<string | null>(null);
  const [at, setAt] = React.useState(-1);
  const [shut, setShut] = React.useState<Set<string>>(new Set());
  const [busy, setBusy] = React.useState(false);
  const [done, setDone] = React.useState<Done | null>(null);
  const queryBox = React.useRef<HTMLInputElement>(null);
  const asked = React.useRef(0);
  const live = React.useRef(true);
  React.useLayoutEffect(() => {
    live.current = true;
    return () => {
      live.current = false;
    };
  }, []);
  const sid = encodeURIComponent(sessionId);
```

New:

```tsx
  const spec = st.search;
  const { result, error, at, setAt, run } = useWorkspaceSearch(sessionId, paneId, spec);
  const [shut, setShut] = React.useState<Set<string>>(new Set());
  const [busy, setBusy] = React.useState(false);
  const [done, setDone] = React.useState<Done | null>(null);
  const queryBox = React.useRef<HTMLInputElement>(null);
  const sid = encodeURIComponent(sessionId);
```

**`web/editor/WorkspaceSearch.tsx`**, in `SearchTab`: delete everything from

```tsx
  const run = React.useCallback(async () => {
```

to the end of the effect that opens the watch, whose last line is

```tsx
  }, [sid, run]);
```

The effect of `st.searchFocus` follows directly.

**`web/editor/WorkspaceSearch.tsx`**, in `replace`. Old:

```tsx
    const body = {
      q: now.query,
      regex: now.regexp,
      case: now.caseSensitive,
      word: now.word,
      include: now.include,
      exclude: now.exclude,
      replace: now.replace,
```

New:

```tsx
    const body = {
      ...searchQuery(now),
      replace: now.replace,
```

**`eslint-suppressions.json`**, the entry of `web/editor/WorkspaceSearch.tsx`. Old:

```json
    "id-length": {
      "count": 38
    },
    "react-hooks/exhaustive-deps": {
      "count": 2
    }
  },
```

New:

```json
    "id-length": {
      "count": 33
    }
  },
```

and a new entry directly before `"web/instrumentation/signal_emitter.ts": {`:

```json
  "web/editor/use_workspace_search.ts": {
    "react-hooks/exhaustive-deps": {
      "count": 2
    }
  },
```

**`scripts/baselines/entries/window-editor-search.json`**, the whole file:

```json
{
  "file_size": {
    "substrate-ui/web/editor/WorkspaceSearch.tsx": 680
  }
}
```

Then `npx prettier --write web/editor/use_workspace_search.ts web/editor/WorkspaceSearch.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function useWorkspaceSearch(" web/editor/use_workspace_search.ts`
- `sh -c '! grep -nE "daemonEvents|onBufferEdit|Signal\.EDITOR_SEARCH_QUERIED|setResult" web/editor/WorkspaceSearch.tsx'` (the opening comment names the signal until card 793)
- `python3 -c "import json; json.load(open('eslint-suppressions.json'))"`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npm run --silent signals` returns 0
- `npx eslint web/editor/use_workspace_search.ts web/editor/WorkspaceSearch.tsx` returns 0
- `npx prettier --check web/editor/use_workspace_search.ts web/editor/WorkspaceSearch.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/search_rows.spec.ts web/editor/__tests__/editor_pane_state.spec.ts` returns 0

## observation contract

The window gates run at the close of the pass: `editor_search` queries, refuses a bad pattern, edits a buffer and changes a file on disk; `write_rate` counts the search's requests while a session writes.

## done criteria

`SearchTab` asks `useWorkspaceSearch` for the result and for another run, and opens no stream of its own.

## notes

- Existing parts used: `unsavedBuffers` and `onBufferEdit` of `buffers.ts`, `daemonFetch` and `daemonEvents`, `editorFor`, `SearchResult`.
- The two dependency findings move with their effects: `editor` is left out on purpose today, and a longer list could change when they run.
- `SearchSpec` in `search_rows.ts` is not used for the fields: `scripts/dead_code_baseline.json` holds it as unused, and the fields have a type already, `EditorState["search"]`.
- The settings do not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no new tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gates of the close.
- [x] At most two files modified, one concept.

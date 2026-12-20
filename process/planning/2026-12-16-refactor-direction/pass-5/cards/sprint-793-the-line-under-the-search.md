---
id: 793
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 793 — the line under the search

## scope

In substrate-ui, the line between the search's boxes and its results moves from `SearchTab` to the component `SearchSummary` in `web/editor/SearchSummary.tsx`: how much was found or why the search was refused, the undo of the last replace, and the switch that shows the globs. The description at the top of `WorkspaceSearch.tsx` then says what the file holds and no history.

## prerequisites

- 792 (changes `WorkspaceSearch.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/WorkspaceSearch.tsx`
- `web/editor/search_look.ts`
- `web/editor/search_rows.ts`
- `web/editor/use_search_replace.ts`
- `eslint-suppressions.json`, the entry of `web/editor/WorkspaceSearch.tsx`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The text is, character for character, what it is today: the refusal; nothing before a search; `no matches`; or `N names · M matches in K files`, with `(the first only)` after it when the server cut the list, and each noun singular for one.

## artifact contract

### Files created

- `web/editor/SearchSummary.tsx`

### Files modified

- `web/editor/WorkspaceSearch.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/SearchSummary.tsx`**, the whole file:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The line under the search's boxes: how much was found or why the search was refused, the undo of
// the last replace, and the switch that shows the files to include and exclude.

import * as React from "react";
import type { EditorState } from "./editor_pane_state";
import { DIM, FAINT, TEXT, glyph } from "./search_look";
import type { SearchResult } from "./search_rows";
import type { Replaced } from "./use_search_replace";

const counted = (count: number, one: string, many: string): string =>
  `${count} ${count === 1 ? one : many}`;

function countsOf(result: SearchResult): string {
  const names = result.names.length;
  const files = result.files.length;
  return [
    names ? counted(names, "name", "names") : "",
    files
      ? `${counted(result.matches, "match", "matches")} in ${counted(files, "file", "files")}`
      : "",
  ]
    .filter(Boolean)
    .join(" · ");
}

function summaryOf(result: SearchResult | null, error: string | null): string {
  if (error) return error;
  if (!result) return "";
  const counts = countsOf(result);
  if (!counts) return "no matches";
  return result.truncated ? `${counts} (the first only)` : counts;
}

export function SearchSummary({
  result,
  error,
  fields,
  done,
  busy,
  onUndo,
  onDetails,
}: {
  result: SearchResult | null;
  error: string | null;
  fields: EditorState["search"];
  done: Replaced | null;
  busy: boolean;
  onUndo: () => void;
  onDetails: () => void;
}): React.ReactElement {
  return (
    <div
      style={{
        display: "flex",
        alignItems: "baseline",
        gap: 6,
        padding: "0 12px 6px",
        fontSize: 10,
      }}
    >
      <span
        data-search-summary="1"
        style={{
          flex: 1,
          minWidth: 0,
          color: error ? "#c88282" : DIM,
          whiteSpace: "nowrap",
          overflow: "hidden",
          textOverflow: "ellipsis",
        }}
      >
        {summaryOf(result, error)}
      </span>
      {done && (
        <span
          data-search-undo="1"
          title={`undo the last replace: ${done.count} in ${counted(done.files.length, "file", "files")}`}
          onClick={onUndo}
          style={{ ...glyph(), color: busy ? FAINT : TEXT }}
        >
          undo
        </span>
      )}
      <span
        data-search-details="1"
        data-on={fields.details ? "1" : "0"}
        title="files to include and exclude"
        onClick={onDetails}
        style={{
          ...glyph(),
          color: fields.details || fields.include || fields.exclude ? TEXT : DIM,
        }}
      >
        …
      </span>
    </div>
  );
}
```

**`web/editor/WorkspaceSearch.tsx`**, the description at the top, which is every comment line after the copyright line. New:

```tsx
// The left column's search of the session's workspace: the boxes, the line that sums up what was
// found, and the results, with the keys that step through them. A match opens its file at its
// line, a name its file or, in the files tree, its folder. ⌘⇧F opens it.
```

**`web/editor/WorkspaceSearch.tsx`**, the imports. Old:

```tsx
import { DIM, FAINT, TEXT, glyph } from "./search_look";
import { SearchFields } from "./SearchFields";
import { SearchResults } from "./SearchResults";
```

New:

```tsx
import { SearchFields } from "./SearchFields";
import { SearchResults } from "./SearchResults";
import { SearchSummary } from "./SearchSummary";
```

**`web/editor/WorkspaceSearch.tsx`**, in `SearchTab`: delete the whole of `const matches`, `const counts` and `const summary`, which stand between `keys` and `return (`.

**`web/editor/WorkspaceSearch.tsx`**, in the markup: the `<div>` between `<SearchFields … />` and `<div data-search-results="1" …>`, which holds the summary, the undo and `…`, becomes:

```tsx
      <SearchSummary
        result={result}
        error={error}
        fields={spec}
        done={done}
        busy={busy}
        onUndo={() => void undoReplace()}
        onDetails={() => set({ details: !spec.details })}
      />
```

The file then has these imports, in this order:

```tsx
import * as React from "react";
import { editorFor } from "./editor_pane_state";
import { SearchFields } from "./SearchFields";
import { SearchResults } from "./SearchResults";
import { SearchSummary } from "./SearchSummary";
import { searchRows, type SearchName } from "./search_rows";
import { useSearchReplace } from "./use_search_replace";
import { useWorkspaceSearch } from "./use_workspace_search";
import { EditorColumnFoldedCause, EditorFileOpenedHow } from "../vocabulary/signals.gen";
import { find } from "./focused_group";
import { openFile } from "./tabs";
import { foldColumn } from "./editor_layout";
```

**`eslint-suppressions.json`**, the entry of `web/editor/WorkspaceSearch.tsx`. Old:

```json
  "web/editor/WorkspaceSearch.tsx": {
    "@typescript-eslint/unbound-method": {
      "count": 3
    },
    "complexity": {
      "count": 1
    },
    "id-length": {
      "count": 7
    }
  },
```

New:

```json
  "web/editor/WorkspaceSearch.tsx": {
    "@typescript-eslint/unbound-method": {
      "count": 3
    },
    "id-length": {
      "count": 7
    }
  },
```

Then `npx prettier --write web/editor/SearchSummary.tsx web/editor/WorkspaceSearch.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function SearchSummary({" web/editor/SearchSummary.tsx`
- `sh -c '! grep -nE "data-search-(summary|undo|details)|[Ss]print|RESEARCH|BLACKBOARD" web/editor/WorkspaceSearch.tsx'`
- `grep -nE "^export function (openSearch|SearchTab)\(" web/editor/WorkspaceSearch.tsx`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/SearchSummary.tsx web/editor/WorkspaceSearch.tsx` returns 0
- `npx prettier --check web/editor/SearchSummary.tsx web/editor/WorkspaceSearch.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/search_rows.spec.ts web/editor/__tests__/editor_pane_state.spec.ts` returns 0

## observation contract

The window gate `editor_search` runs at the close of the pass and reads the summary's text, the undo and the switch.

## done criteria

`WorkspaceSearch.tsx` holds `openSearch` and `SearchTab`, which joins the parts, and nothing they draw.

## notes

- Existing parts used: the colours and `glyph` of `search_look.ts`, the types `SearchResult` and `Replaced`.
- The undo's colour was set after `glyph(busy)`, so only `color` of it depends on `busy`; `glyph()` gives the rest.
- The old description told the sprints of the file; what it said of the requests stands at the top of `use_workspace_search.ts` and `use_search_replace.ts` (rule 8).
- `openSearch` stays here: `web/app/App.tsx`, which the group `window-app` cards, imports it by this path.
- The setting does not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gate of the close.
- [x] At most two files modified, one concept.

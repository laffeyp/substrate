---
id: 791
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 791 — the results of the search

## scope

In substrate-ui, the list of what the workspace search found moves from `SearchTab` to the component `SearchResults` in `web/editor/SearchResults.tsx`: a row for each name, a row for each file with its count, and a row for each match under an open file. `SearchTab` keeps which row is stepped to and which files are shut.

## prerequisites

- 790 (creates `ReplaceTarget`; changes `WorkspaceSearch.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/WorkspaceSearch.tsx`
- `web/editor/search_look.ts`
- `web/editor/search_rows.ts`
- `web/editor/use_search_replace.ts`
- `web/surface/input/attachment_chips.ts`
- `web/surface/context_menu.ts`
- `eslint-suppressions.json`, the entry of `web/editor/WorkspaceSearch.tsx`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The step `at` counts the names first, then the matches.
- The ↵ of a file or of a match is drawn only while there is a replacement text, and its click does not reach the row.
- A name, a file and a match each drag, and offer by right-click, the chip they do today.
- Every `data-search-*` attribute, `data-kind`, `data-at` and class stays as it is.

## artifact contract

### Files created

- `web/editor/SearchResults.tsx`

### Files modified

- `web/editor/WorkspaceSearch.tsx`
- `eslint-suppressions.json`, `scripts/baselines/entries/window-editor-search.json` (settings)

### Edits

**`web/editor/SearchResults.tsx`**, the whole file:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// What the workspace search found, as rows: the names of files and folders first, then each file
// with its count and a row for each match, lit where the server says.

import * as React from "react";
import { BRIGHT, DIM, FAINT, TEXT, glyph } from "./search_look";
import {
  nameParts,
  type SearchFile,
  type SearchName,
  type SearchResult,
  type SearchRow,
} from "./search_rows";
import type { ReplaceTarget } from "./use_search_replace";
import { openMenu } from "../surface/context_menu";
import {
  addItem,
  dragChip,
  fileChip,
  folderChip,
  lineChip,
} from "../surface/input/attachment_chips";
import type { Chip } from "../surface/input/input_draft";
import { ContextMenuOpenedSource } from "../vocabulary/signals.gen";

const SELECT = "#2e3138";
const LIT: React.CSSProperties = {
  color: BRIGHT,
  background: "rgba(130,165,200,.25)",
  borderRadius: 2,
};
const FOLDER: React.CSSProperties = {
  color: FAINT,
  fontSize: 10,
  overflow: "hidden",
  textOverflow: "ellipsis",
  minWidth: 0,
};

const openChipMenu = (event: React.MouseEvent, chip: Chip, paneId: number): void =>
  openMenu(event, ContextMenuOpenedSource.SEARCH, [addItem(paneId, chip)], paneId);

function litText(text: string, spans: [number, number][]): React.ReactNode[] {
  const parts: React.ReactNode[] = [];
  let from = 0;
  spans.forEach(([start, end], index) => {
    if (start > from) parts.push(text.slice(from, start));
    parts.push(
      <span key={index} style={LIT}>
        {text.slice(start, end)}
      </span>,
    );
    from = end;
  });
  parts.push(text.slice(from));
  return parts;
}

function NameRow({
  paneId,
  found,
  current,
  onPick,
}: {
  paneId: number;
  found: SearchName;
  current: boolean;
  onPick: () => void;
}): React.ReactElement {
  const { name, nameLit, dir, dirLit } = nameParts(found);
  const isFolder = found.kind === "dir";
  const chip = isFolder ? folderChip(found.path) : fileChip(found.path);
  return (
    <div
      data-search-name={found.path}
      data-kind={found.kind}
      data-at={current ? "1" : "0"}
      onClick={onPick}
      onContextMenu={(event) => openChipMenu(event, chip, paneId)}
      draggable
      onDragStart={(event) => dragChip(event, chip)}
      style={{
        display: "flex",
        alignItems: "baseline",
        gap: 6,
        padding: "2px 10px",
        cursor: "pointer",
        fontSize: 11,
        whiteSpace: "nowrap",
        minWidth: 0,
        background: current ? SELECT : undefined,
      }}
    >
      <span style={{ color: TEXT, flex: "none" }}>
        {litText(name, nameLit)}
        {isFolder ? "/" : ""}
      </span>
      <span style={FOLDER}>{litText(dir, dirLit)}</span>
    </div>
  );
}

function ReplaceKey({
  title,
  scope,
  target,
  onReplace,
}: {
  title: string;
  scope: "file" | "one";
  target: string;
  onReplace: () => void;
}): React.ReactElement {
  return (
    <span
      className="hover-search-act"
      {...{ [`data-search-replace-${scope}`]: target }}
      title={title}
      onClick={(event) => {
        event.stopPropagation();
        onReplace();
      }}
      style={glyph()}
    >
      ↵
    </span>
  );
}

function FileRow({
  paneId,
  file,
  open,
  replacing,
  onFold,
  onReplace,
}: {
  paneId: number;
  file: SearchFile;
  open: boolean;
  replacing: boolean;
  onFold: () => void;
  onReplace: () => void;
}): React.ReactElement {
  const slash = file.path.lastIndexOf("/");
  const count = file.lines.reduce((total, line) => total + line.ranges.length, 0);
  return (
    <div
      className="hover-search-row"
      onClick={onFold}
      onContextMenu={(event) => openChipMenu(event, fileChip(file.path), paneId)}
      draggable
      onDragStart={(event) => dragChip(event, fileChip(file.path))}
      style={{
        display: "flex",
        alignItems: "baseline",
        gap: 6,
        padding: "2px 10px",
        cursor: "pointer",
        fontSize: 11,
        color: TEXT,
        whiteSpace: "nowrap",
      }}
    >
      <span style={{ color: DIM, fontSize: 9, width: 8, flex: "none" }}>{open ? "▾" : "▸"}</span>
      <span style={{ flex: "none" }}>{file.path.slice(slash + 1)}</span>
      <span style={FOLDER}>{slash > 0 ? file.path.slice(0, slash) : ""}</span>
      <span style={{ marginLeft: "auto", display: "flex", gap: 6, flex: "none" }}>
        {replacing && (
          <ReplaceKey
            title="replace in this file"
            scope="file"
            target={file.path}
            onReplace={onReplace}
          />
        )}
        <span data-search-count={file.path} style={{ color: DIM, fontSize: 10 }}>
          {count}
        </span>
      </span>
    </div>
  );
}

const matchKey = (row: SearchRow): string => `${row.path}:${row.line}:${row.index}`;

function MatchRow({
  paneId,
  row,
  current,
  replacing,
  onPick,
  onReplace,
}: {
  paneId: number;
  row: SearchRow;
  current: boolean;
  replacing: boolean;
  onPick: () => void;
  onReplace: () => void;
}): React.ReactElement {
  const chip = lineChip(row.path, row.line);
  return (
    <div
      data-search-line={`${row.path}:${row.line}`}
      data-search-match={matchKey(row)}
      data-at={current ? "1" : "0"}
      className="hover-search-row"
      onClick={onPick}
      onContextMenu={(event) => openChipMenu(event, chip, paneId)}
      draggable
      onDragStart={(event) => dragChip(event, chip)}
      style={{
        display: "flex",
        gap: 6,
        padding: "1.5px 10px 1.5px 22px",
        cursor: "pointer",
        fontSize: 10.5,
        whiteSpace: "nowrap",
        overflow: "hidden",
        background: current ? SELECT : undefined,
      }}
    >
      <span style={{ color: FAINT, width: 18, textAlign: "right", flex: "none" }}>{row.line}</span>
      <span
        style={{
          color: DIM,
          overflow: "hidden",
          textOverflow: "ellipsis",
          minWidth: 0,
          flex: 1,
        }}
      >
        {row.text.slice(0, row.from)}
        <span style={LIT}>{row.text.slice(row.from, row.to)}</span>
        {row.text.slice(row.to)}
      </span>
      {replacing && (
        <ReplaceKey
          title="replace this match"
          scope="one"
          target={matchKey(row)}
          onReplace={onReplace}
        />
      )}
    </div>
  );
}

export function SearchResults({
  paneId,
  result,
  rows,
  at,
  shut,
  replacing,
  onName,
  onFold,
  onRow,
  onReplace,
}: {
  paneId: number;
  result: SearchResult;
  rows: readonly SearchRow[];
  at: number;
  shut: ReadonlySet<string>;
  replacing: boolean;
  onName: (index: number) => void;
  onFold: (path: string) => void;
  onRow: (index: number) => void;
  onReplace: (target: ReplaceTarget) => void;
}): React.ReactElement {
  const { names, files } = result;
  return (
    <>
      {names.map((found, index) => (
        <NameRow
          key={`${found.kind}:${found.path}`}
          paneId={paneId}
          found={found}
          current={index === at}
          onPick={() => onName(index)}
        />
      ))}
      {names.length > 0 && rows.length > 0 && <div style={{ height: 6 }} />}
      {files.map((file) => {
        const open = !shut.has(file.path);
        return (
          <div key={file.path} data-search-file={file.path}>
            <FileRow
              paneId={paneId}
              file={file}
              open={open}
              replacing={replacing}
              onFold={() => onFold(file.path)}
              onReplace={() => onReplace({ path: file.path })}
            />
            {open &&
              rows.map((row, index) =>
                row.path === file.path ? (
                  <MatchRow
                    key={matchKey(row)}
                    paneId={paneId}
                    row={row}
                    current={names.length + index === at}
                    replacing={replacing}
                    onPick={() => onRow(index)}
                    onReplace={() =>
                      onReplace({ path: row.path, line: row.line, index: row.index })
                    }
                  />
                ) : null,
              )}
          </div>
        );
      })}
    </>
  );
}
```

**`web/editor/WorkspaceSearch.tsx`**, the imports. Old:

```tsx
import { nameParts, searchRows, type SearchName } from "./search_rows";
```

New:

```tsx
import { SearchResults } from "./SearchResults";
import { searchRows, type SearchName } from "./search_rows";
```

Old:

```tsx
import {
  ContextMenuOpenedSource,
  EditorColumnFoldedCause,
  EditorFileOpenedHow,
} from "../vocabulary/signals.gen";
import {
  addItem,
  dragChip,
  fileChip,
  folderChip,
  lineChip,
} from "../surface/input/attachment_chips";
import { openMenu } from "../surface/context_menu";
```

New:

```tsx
import { EditorColumnFoldedCause, EditorFileOpenedHow } from "../vocabulary/signals.gen";
```

**`web/editor/WorkspaceSearch.tsx`**, the constants. Old:

```tsx
const CARD = "#212327";
const SELECT = "#2e3138";
const LIT: React.CSSProperties = {
  color: BRIGHT,
  background: "rgba(130,165,200,.25)",
  borderRadius: 2,
};
```

New:

```tsx
const CARD = "#212327";
```

**`web/editor/WorkspaceSearch.tsx`**, in `SearchTab`, after `goName` and before `const total`:

```tsx
  const fold = (path: string) => {
    const next = new Set(shut);
    if (!next.delete(path)) next.add(path);
    setShut(next);
  };
```

**`web/editor/WorkspaceSearch.tsx`**, in `SearchTab`: delete the line `const replacing = !!spec.replace;`.

**`web/editor/WorkspaceSearch.tsx`**, in `SearchTab`: the children of `<div data-search-results="1" …>`, from `{names.map((n, k) => {` to the `})}` that ends `{result?.files.map((f) => {`, become:

```tsx
        {result && (
          <SearchResults
            paneId={paneId}
            result={result}
            rows={rows}
            at={at}
            shut={shut}
            replacing={!!spec.replace}
            onName={goName}
            onFold={fold}
            onRow={go}
            onReplace={(target) => void replace(target)}
          />
        )}
```

**`eslint-suppressions.json`**, in the entry of `web/editor/WorkspaceSearch.tsx`. Old:

```json
    "id-length": {
      "count": 30
    }
```

New:

```json
    "id-length": {
      "count": 11
    }
```

**`scripts/baselines/entries/window-editor-search.json`**. Old:

```json
    "substrate-ui/web/editor/WorkspaceSearch.tsx": 555
```

New:

```json
    "substrate-ui/web/editor/WorkspaceSearch.tsx": null
```

Then `npx prettier --write web/editor/SearchResults.tsx web/editor/WorkspaceSearch.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function SearchResults({" web/editor/SearchResults.tsx`
- `sh -c '! grep -nE "data-search-(name|file|match|count)|openMenu|dragChip|LIT" web/editor/WorkspaceSearch.tsx'`
- `sh -c 'test $(wc -l < web/editor/WorkspaceSearch.tsx) -lt 500'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/SearchResults.tsx web/editor/WorkspaceSearch.tsx` returns 0
- `npx prettier --check web/editor/SearchResults.tsx web/editor/WorkspaceSearch.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/search_rows.spec.ts` returns 0

## observation contract

The window gates run at the close of the pass: `editor_search` reads the rows, opens a match, steps through them and replaces from a row; `editor_context_menu` and `editor_drag_chips` take a chip from a name, a file and a match.

## done criteria

The results are drawn by `SearchResults`, and `WorkspaceSearch.tsx` is under 500 lines.

## notes

- Existing parts used: `nameParts` and the types of `search_rows.ts`, the chips of `attachment_chips.ts`, `openMenu`, the colours and `glyph` of `search_look.ts`.
- The server sends `names` and `files` with each result; the old code read them through `result?.` because the result itself can be null, and `SearchTab` now asks that once.
- The component is drawn in the container that scrolls, which stays in `SearchTab`.
- The settings do not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gates of the close.
- [x] At most two files modified, one concept.

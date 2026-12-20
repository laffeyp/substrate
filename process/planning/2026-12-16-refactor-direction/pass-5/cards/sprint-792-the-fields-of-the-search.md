---
id: 792
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 792 — the fields of the search

## scope

In substrate-ui, the boxes a search is typed in move from `SearchTab` to the component `SearchFields` in `web/editor/SearchFields.tsx`: the query with its three switches, the replacement with its two keys, and the globs behind `…`. `SearchTab` keeps the key handler and the query box's ref, because stepping, replacing and the focus are its own.

## prerequisites

- 791 (changes `WorkspaceSearch.tsx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/WorkspaceSearch.tsx`
- `web/editor/search_look.ts`
- `web/editor/editor_pane_state.ts`
- `eslint-suppressions.json`, the entry of `web/editor/WorkspaceSearch.tsx`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each change of a field writes the pane's `search` through `set`, and nothing else.
- `data-search-input`, `data-search-toggle`, `data-search-next` and `data-search-replace="all"` stay as they are, with their titles and placeholders.
- The query box keeps the ref that the focus effect uses.

## artifact contract

### Files created

- `web/editor/SearchFields.tsx`

### Files modified

- `web/editor/WorkspaceSearch.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/SearchFields.tsx`**, the whole file:

```tsx
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The boxes of the workspace search: the query with match case, whole word and regular expression,
// the replacement with its next and replace-all keys, and the files to include and to exclude.

import * as React from "react";
import type { EditorState } from "./editor_pane_state";
import { BRIGHT, DIM, FAINT, glyph } from "./search_look";

type Fields = EditorState["search"];

const BOX: React.CSSProperties = {
  display: "flex",
  alignItems: "center",
  gap: 6,
  margin: "0 10px 6px",
  padding: "4px 8px",
  borderRadius: 4,
  background: "#212327",
  fontSize: 11,
};
const FIELD: React.CSSProperties = {
  flex: 1,
  minWidth: 0,
  background: "transparent",
  border: "none",
  outline: "none",
  color: BRIGHT,
  font: "inherit",
  fontSize: 11,
  padding: 0,
};

function Field({
  name,
  value,
  placeholder,
  color,
  box,
  onChange,
  onKeys,
}: {
  name: string;
  value: string;
  placeholder: string;
  color: string;
  box?: React.RefObject<HTMLInputElement>;
  onChange: (value: string) => void;
  onKeys: (event: React.KeyboardEvent) => void;
}): React.ReactElement {
  return (
    <input
      ref={box}
      data-search-input={name}
      value={value}
      placeholder={placeholder}
      spellCheck={false}
      onChange={(event) => onChange(event.target.value)}
      onKeyDown={onKeys}
      style={{ ...FIELD, color }}
    />
  );
}

function Switch({
  name,
  title,
  label,
  isOn,
  decoration,
  onFlip,
}: {
  name: string;
  title: string;
  label: string;
  isOn: boolean;
  decoration?: "underline";
  onFlip: () => void;
}): React.ReactElement {
  return (
    <span
      data-search-toggle={name}
      data-on={isOn ? "1" : "0"}
      title={title}
      onClick={onFlip}
      style={{
        cursor: "pointer",
        color: isOn ? BRIGHT : DIM,
        userSelect: "none",
        fontSize: 10.5,
        flex: "none",
        textDecoration: decoration,
      }}
    >
      {label}
    </span>
  );
}

export function SearchFields({
  fields,
  busy,
  queryBox,
  onChange,
  onKeys,
  onNext,
  onReplaceAll,
}: {
  fields: Fields;
  busy: boolean;
  queryBox: React.RefObject<HTMLInputElement>;
  onChange: (patch: Partial<Fields>) => void;
  onKeys: (event: React.KeyboardEvent) => void;
  onNext: () => void;
  onReplaceAll: () => void;
}): React.ReactElement {
  return (
    <>
      <div style={BOX}>
        <Field
          name="query"
          value={fields.query}
          placeholder="search"
          color={BRIGHT}
          box={queryBox}
          onChange={(query) => onChange({ query })}
          onKeys={onKeys}
        />
        <Switch
          name="case"
          title="match case"
          label="Aa"
          isOn={fields.caseSensitive}
          onFlip={() => onChange({ caseSensitive: !fields.caseSensitive })}
        />
        <Switch
          name="word"
          title="match whole word"
          label="ab"
          isOn={fields.word}
          decoration="underline"
          onFlip={() => onChange({ word: !fields.word })}
        />
        <Switch
          name="regexp"
          title="regular expression"
          label=".*"
          isOn={fields.regexp}
          onFlip={() => onChange({ regexp: !fields.regexp })}
        />
      </div>
      <div style={BOX}>
        <Field
          name="replace"
          value={fields.replace}
          placeholder="replace"
          color={fields.replace ? BRIGHT : FAINT}
          onChange={(replace) => onChange({ replace })}
          onKeys={onKeys}
        />
        <span data-search-next="1" title="next match (↵)" onClick={onNext} style={glyph()}>
          ↵
        </span>
        <span
          data-search-replace="all"
          title="replace every match (⌘⇧↵)"
          onClick={onReplaceAll}
          style={glyph(busy)}
        >
          all
        </span>
      </div>
      {fields.details && (
        <>
          <div style={BOX}>
            <Field
              name="include"
              value={fields.include}
              placeholder="files to include"
              color={BRIGHT}
              onChange={(include) => onChange({ include })}
              onKeys={onKeys}
            />
          </div>
          <div style={BOX}>
            <Field
              name="exclude"
              value={fields.exclude}
              placeholder="files to exclude"
              color={BRIGHT}
              onChange={(exclude) => onChange({ exclude })}
              onKeys={onKeys}
            />
          </div>
        </>
      )}
    </>
  );
}
```

**`web/editor/WorkspaceSearch.tsx`**, the imports. Old:

```tsx
import { BRIGHT, DIM, FAINT, TEXT, glyph } from "./search_look";
import { SearchResults } from "./SearchResults";
```

New:

```tsx
import { DIM, FAINT, TEXT, glyph } from "./search_look";
import { SearchFields } from "./SearchFields";
import { SearchResults } from "./SearchResults";
```

**`web/editor/WorkspaceSearch.tsx`**: delete `const CARD = "#212327";`.

**`web/editor/WorkspaceSearch.tsx`**, in `SearchTab`: delete the whole of `const box`, `const field` and `const toggle`, which stand between `keys` and `const matches`.

**`web/editor/WorkspaceSearch.tsx`**, in the markup: the first three children of `<div data-editor-search="1" …>`, from the first `<div style={box}>` to the `)}` that ends `{spec.details && (`, become:

```tsx
      <SearchFields
        fields={spec}
        busy={busy}
        queryBox={queryBox}
        onChange={set}
        onKeys={keys}
        onNext={next}
        onReplaceAll={() => void replace()}
      />
```

**`eslint-suppressions.json`**, in the entry of `web/editor/WorkspaceSearch.tsx`. Old:

```json
    "id-length": {
      "count": 11
    }
```

New:

```json
    "id-length": {
      "count": 7
    }
```

Then `npx prettier --write web/editor/SearchFields.tsx web/editor/WorkspaceSearch.tsx`, and stage the files.

### Content assertions

- `grep -n "^export function SearchFields({" web/editor/SearchFields.tsx`
- `sh -c '! grep -nE "<input|data-search-toggle|const (box|field|toggle|CARD)" web/editor/WorkspaceSearch.tsx'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/SearchFields.tsx web/editor/WorkspaceSearch.tsx` returns 0
- `npx prettier --check web/editor/SearchFields.tsx web/editor/WorkspaceSearch.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/search_rows.spec.ts web/editor/__tests__/editor_pane_state.spec.ts` returns 0

## observation contract

The window gate `editor_search` runs at the close of the pass: it types in each box, flips each switch, steps with ↵ and replaces all with ⌘⇧↵.

## done criteria

The search's boxes are drawn by `SearchFields`.

## notes

- Existing parts used: the colours and `glyph` of `search_look.ts`, `EditorState["search"]`.
- The four inputs and the three switches were each written out; they are `Field` and `Switch`. Both are declared at the top level of the module, so an input keeps its focus while its text changes.
- The setting does not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gate of the close.
- [x] At most two files modified, one concept.

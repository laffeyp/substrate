---
id: 788
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 788 — the look of the search

## scope

In substrate-ui, the colours that the parts of the workspace search share, and the style of its small controls (`glyph`), move from `web/editor/WorkspaceSearch.tsx` to `web/editor/search_look.ts`. The unused second name of the shown pane's store, `const editor = shownEditor`, goes.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `web/editor/WorkspaceSearch.tsx`
- `web/editor/InspectorSection.tsx`, which holds the inspector's colours the same way
- `eslint-suppressions.json`, the entry of `web/editor/WorkspaceSearch.tsx`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No colour changes.

## artifact contract

### Files created

- `web/editor/search_look.ts`

### Files modified

- `web/editor/WorkspaceSearch.tsx`
- `eslint-suppressions.json` (setting)

### Edits

**`web/editor/search_look.ts`**, the whole file:

```ts
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// The colours the parts of the workspace search share, and the style of its small controls.

import type { CSSProperties } from "react";

export const FAINT = "#4a4e55";
export const DIM = "#62676f";
export const TEXT = "#b9bec5";
export const BRIGHT = "#e2e5e9";

export const glyph = (dim = false): CSSProperties => ({
  cursor: "pointer",
  color: dim ? FAINT : DIM,
  userSelect: "none",
  fontSize: 10.5,
  flex: "none",
});
```

**`web/editor/WorkspaceSearch.tsx`**, lines 24–26. Old:

```tsx
import { editor as shownEditor, editorFor } from "./editor_pane_state";
const editor = shownEditor;
import { nameParts, searchRows, type SearchName, type SearchResult } from "./search_rows";
```

New:

```tsx
import { editorFor } from "./editor_pane_state";
import { BRIGHT, DIM, FAINT, TEXT, glyph } from "./search_look";
import { nameParts, searchRows, type SearchName, type SearchResult } from "./search_rows";
```

**`web/editor/WorkspaceSearch.tsx`**, lines 49–54. Old:

```tsx
const CARD = "#212327";
const SELECT = "#2e3138";
const FAINT = "#4a4e55";
const DIM = "#62676f";
const TEXT = "#b9bec5";
const BRIGHT = "#e2e5e9";
```

New:

```tsx
const CARD = "#212327";
const SELECT = "#2e3138";
```

**`web/editor/WorkspaceSearch.tsx`**, in `SearchTab`, lines 378–384: delete

```tsx
  const glyph = (dim = false): React.CSSProperties => ({
    cursor: "pointer",
    color: dim ? FAINT : DIM,
    userSelect: "none",
    fontSize: 10.5,
    flex: "none",
  });
```

**`eslint-suppressions.json`**, in the entry of `web/editor/WorkspaceSearch.tsx`. Old:

```json
  "web/editor/WorkspaceSearch.tsx": {
    "@typescript-eslint/no-unused-vars": {
      "count": 1
    },
    "@typescript-eslint/unbound-method": {
```

New:

```json
  "web/editor/WorkspaceSearch.tsx": {
    "@typescript-eslint/unbound-method": {
```

Then `npx prettier --write web/editor/search_look.ts web/editor/WorkspaceSearch.tsx`, and stage the files.

### Content assertions

- `grep -n "^export const glyph" web/editor/search_look.ts`
- `sh -c '! grep -nE "shownEditor|const (FAINT|DIM|TEXT|BRIGHT|glyph)" web/editor/WorkspaceSearch.tsx'`

### Command exit codes

From the root of substrate-ui:

- `npm run --silent typecheck` returns 0
- `npx eslint web/editor/search_look.ts web/editor/WorkspaceSearch.tsx` returns 0
- `npx prettier --check web/editor/search_look.ts web/editor/WorkspaceSearch.tsx` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `sh -c '! uv run --project . python scripts/check_names.py | grep "substrate-ui/web/editor/"'` returns 0
- `npx tsx --test web/editor/__tests__/search_rows.spec.ts` returns 0

## observation contract

The window gate `editor_search` runs at the close of the pass and reads the search tab.

## done criteria

Each shared colour of the search is written once, in `search_look.ts`.

## notes

- `CARD`, `SELECT` and `LIT` stay for now: each is used by one part only, and goes with that part in cards 791 and 792 (rule 7).
- Named as `codemirror/code_look.ts` is. The inspector's colours in `InspectorSection.tsx` are the inspector's own; four have the same values, and the two areas change for different reasons (rule 12).
- The size baseline does not change: the file is about 11 lines shorter, within the check's slack of 50.
- The setting does not count toward the card's two files.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] The observation contract names the gate of the close.
- [x] At most two files modified, one concept.

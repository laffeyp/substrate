---
id: 799
status: pending
phase: 5
pass_kind: docs
---

# Sprint 799 — the registry names the editor's parts

## scope

In substrate-ui, two texts that name the pieces moved by cards 781–798 name their new homes: the canonical home registry of `WORKING_AGREEMENT.md`, and the description at the top of `harness/shakeout/write_rate.ts`, which says whose watch handlers send the requests it counts.

## prerequisites

- 787, 793, 798

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Canonical home registry", the rows "The editor view" and "PixelAnchor"
- `harness/shakeout/write_rate.ts`, lines 1–15

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No code of `write_rate.ts` changes.

## artifact contract

### Files created

- none

### Files modified

- `WORKING_AGREEMENT.md`
- `harness/shakeout/write_rate.ts`

### Edits

**`WORKING_AGREEMENT.md`**, in the row that begins `| The editor view: shell, columns, file tree, tab row, inspector, search, quick open |`. Old:

```
`BytesView.tsx`, `LinesView.tsx`, `MarkdownView.tsx`) | Phase 1 from sprint 403
```

New:

```
`BytesView.tsx`, `LinesView.tsx`, `MarkdownView.tsx`; the areas `EditorArea.tsx` arranges: `AnchorStrip.tsx`, `EditorColumn.tsx`, `LeftColumn.tsx`, `RightColumn.tsx`, `EditorTerminal.tsx`, `EditorGroups.tsx`; the parts of the search: `SearchFields.tsx`, `SearchSummary.tsx`, `SearchResults.tsx`; the parts of the tree: `TreeRow.tsx`, `TreeFindBar.tsx`) | Phase 1 from sprint 403
```

**`WORKING_AGREEMENT.md`**, directly after that row, five new rows:

```
| UseColumnSizes: the editor columns' sizes while the view is open, and the drag of an edge | `web/editor/use_column_sizes.ts` | Interface: `useColumnSizes`. Reads, clamps and keeps the sizes through `column_sizes.ts`; emits EDITOR_COLUMN_RESIZED. `EditorArea.tsx` calls it. |
| UseWorkspaceSearch: the workspace search as it runs, and its reasons to run again | `web/editor/use_workspace_search.ts` | Interface: `searchQuery`, `useWorkspaceSearch`. Owns the search's watch stream and emits EDITOR_SEARCH_QUERIED. `WorkspaceSearch.tsx` calls it. |
| UseSearchReplace: the replace over the workspace search and the undo of the last one | `web/editor/use_search_replace.ts` | Interface: `ReplaceTarget`, `Replaced`, `useSearchReplace`. Writes files through PUT …/file or `writeBuffer`; emits EDITOR_SEARCH_REPLACED and EDITOR_SEARCH_REPLACE_UNDONE. `search_look.ts` beside it holds the colours the search's parts share. |
| TreeRows: the files tree's listings as rows | `web/editor/tree_rows.ts` | Pure; imports nothing. Interface: `TreeEntry`, `Listing`, `Row`, `foldersAbove`, `listedRows`. |
| UseTreeListings and UseTreeFind: what the files tree reads, and its find by name | `web/editor/use_tree_listings.ts`, `web/editor/use_tree_find.ts` | Interface: `useTreeListings`, which owns the tree's watch stream; `TreeFind`, `Found`, `useTreeFind`, which emits EDITOR_TREE_FOUND. `FileTree.tsx` calls both. |
```

**`WORKING_AGREEMENT.md`**, in the row that begins `| PixelAnchor:`. Old:

```
`web/editor/EditorArea.tsx` paints it;
```

New:

```
`web/editor/AnchorStrip.tsx` paints it;
```

**`harness/shakeout/write_rate.ts`**, lines 8–11. Old:

```ts
//   - FileTree.tsx's watch handler re-reads every folder the tree has read and the diff on each
//     watch message (D01, D02);
//   - WorkspaceSearch.tsx's watch handler runs the search again 200 ms after each watch message
//     (D09).
```

New:

```ts
//   - use_tree_listings.ts's watch handler re-reads every folder the tree has read and the diff on
//     each watch message (D01, D02);
//   - use_workspace_search.ts's watch handler runs the search again 200 ms after each watch
//     message (D09).
```

Then stage the two files.

### Content assertions

- `grep -c "use_tree_listings.ts\|use_workspace_search.ts" harness/shakeout/write_rate.ts`
- `grep -n "AnchorStrip.tsx. paints it" WORKING_AGREEMENT.md`
- `sh -c 'for f in AnchorStrip.tsx EditorColumn.tsx LeftColumn.tsx RightColumn.tsx EditorTerminal.tsx EditorGroups.tsx SearchFields.tsx SearchSummary.tsx SearchResults.tsx TreeRow.tsx TreeFindBar.tsx use_column_sizes.ts use_workspace_search.ts use_search_replace.ts search_look.ts tree_rows.ts use_tree_listings.ts use_tree_find.ts; do test -f web/editor/$f && grep -q "$f" WORKING_AGREEMENT.md || exit 1; done'`

### Command exit codes

From the root of substrate-ui:

- `npx prettier --check harness/shakeout/write_rate.ts` returns 0
- `npx eslint harness/shakeout/write_rate.ts` returns 0
- `npx tsc -p harness` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0

## observation contract

Not applicable: two texts change and no behavior.

## done criteria

Every new module of the editor has its place in the registry, and no text names a piece by the file it left.

## notes

- The registry asks for a module's row before the module lands. The rows land here in one edit of one long line, in the same chain, so that 18 cards do not each rewrite it.
- `window-move` renames the folder in these texts with the rest.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything to read.
- [x] The signal contract names no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract is needed for texts.
- [x] At most two files modified, one concept.

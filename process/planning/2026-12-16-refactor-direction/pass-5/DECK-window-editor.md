# Deck: window-editor, cards 781–799

The group is `web/editor/` of substrate-ui, 55 files. The cards are written against `d2914853`. They cut the three files over 500 lines by what each piece does, at the folder they have now. Cards 800–820 are unused.

## Concerns

From the plan, pass 5, "The Electron and React layout", and `CHUNKS.md`:

1. No source file is over 500 lines. In this group: `EditorArea.tsx`, `WorkspaceSearch.tsx`, `FileTree.tsx`.
2. A component does one thing (react.dev, "Thinking in React"); the moves are *Extract Class* and *Extract Function*.
3. Nothing the app does is lost, and no behavior changes.

## Searches

At `d2914853`, from the root of substrate-ui.

| Command | Output |
| --- | --- |
| `git ls-files web/editor \| xargs wc -l` | 55 files, 8,828 lines; over 500: `EditorArea.tsx` 809, `WorkspaceSearch.tsx` 756, `FileTree.tsx` 557 |
| `git grep -nE "EditorArea\|FileTree\|WorkspaceSearch\|openSearch\|workspaceFoot\|EDITOR_SIZES\|TREE_(ROW\|INDENT\|LEFT)" -- web harness electron scripts tests ':!web/editor'` | `web/app/App.tsx` imports `EditorArea` and `openSearch`; `harness/shakeout/write_rate.ts` names two files in its description; `scripts/baselines/file_size.json` and `names.json` hold the three files |
| `npx eslint` on the three files with an empty suppressions file in the scratch folder | 24 findings in `EditorArea.tsx`, 49 in `FileTree.tsx`, 47 in `WorkspaceSearch.tsx`, each with its line; the counts in the cards are worked out from them |
| `git grep -nE "const editor = shownEditor" -- web/editor` | 8 files; in the three that are cut it goes |

A probe on two small files typed in the scratch folder, to learn how TypeScript behaves: a `style` that spreads a `Record<string, string>` typechecks with no assertion (card 786), and a `const` condition that holds `!!found` narrows `found` in its branch (card 794). Both exit 0.

### Found by reading

- `EditorArea.tsx`: `EDITOR_SIZES` repeats values of `column_sizes.ts`, and three of its five are read by nothing. The row of cells is written three times, the left tab four times.
- `WorkspaceSearch.tsx`: the six fields of a request are written twice, the write of one file twice, the row's chip twice in each row.
- `FileTree.tsx`: `read(rel, again)` has a boolean that chooses between two jobs; the three `TREE_*` constants are exported and read by no other file.

## Modules, and the ground of each name

The form leaves these names to the cut. Each is the word the code already had for the piece; a hook is named as `centre/use_find.ts` is, a component's file as the component.

| Module | Holds | Ground of the name | Card |
| --- | --- | --- | --- |
| `AnchorStrip.tsx` | the strip of the pixel anchor | the component's name today | 781 |
| `EditorColumn.tsx` | a column's rail, handle, tab row's height, colours | "column", the code's word in `Column`, `foldColumn` and `column_sizes.ts`; the same shape as `InspectorSection.tsx` | 782 |
| `use_column_sizes.ts` | the sizes while the view is open, and the drag | `column_sizes.ts`, which it uses | 783 |
| `LeftColumn.tsx`, `RightColumn.tsx` | the two side columns | the file's description, "the left column", "the right column"; `data-editor-area` | 784, 785 |
| `EditorTerminal.tsx` | the substrate terminal, and the sill it folds to | `terminal` and `sill` today | 786 |
| `EditorGroups.tsx` | the groups on their grid | `Groups` today; it draws what `editor_groups.ts` holds | 787 |
| `search_look.ts` | the colours and small controls of the search | `codemirror/code_look.ts` | 788 |
| `use_workspace_search.ts` | the search as it runs | `WorkspaceSearch` | 789 |
| `use_search_replace.ts` | the replace and its undo | `replace`, `undoReplace`, EDITOR_SEARCH_REPLACED | 790 |
| `SearchResults.tsx` | the rows of what was found | `data-search-results` | 791 |
| `SearchFields.tsx` | the boxes | `field` today | 792 |
| `SearchSummary.tsx` | the line between them | `summary` today, `data-search-summary` | 793 |
| `tree_rows.ts` | listings as rows | `search_rows.ts`, `bytes_rows.ts` | 794 |
| `TreeRow.tsx` | one row | `data-tree-row` | 795 |
| `use_tree_listings.ts` | what the tree reads | `Listing`, `listings` today | 796 |
| `use_tree_find.ts`, `TreeFindBar.tsx` | the find's state, the find's bar | `tree_find.ts`; `data-tree-find-*` | 797, 798 |

The rules of `.dependency-cruiser.cjs` hold: no `.ts` module here imports a component, nothing imports `web/window/`, and no new import closes a cycle.

## Cards

Leaves first within each file. Each card makes one module and takes the piece out of the old one. Three kinds of setting change with them and do not count toward a card's two files: `eslint-suppressions.json`, and the entries `scripts/baselines/entries/window-editor-area.json`, `-search.json` and `-tree.json`, which hold each file's size and names.

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 781 | the-anchor-strip-has-its-module | move | `AnchorStrip.tsx`, `EditorArea.tsx` | none |
| 782 | the-frame-of-a-column | move | `EditorColumn.tsx`, `EditorArea.tsx` | 781 |
| 783 | the-columns-sizes-are-a-hook | move | `use_column_sizes.ts`, `EditorArea.tsx` | 782 |
| 784 | the-left-column | move | `LeftColumn.tsx`, `EditorArea.tsx` | 783 |
| 785 | the-right-column | move | `RightColumn.tsx`, `EditorArea.tsx` | 784 |
| 786 | the-terminal-and-its-sill | move | `EditorTerminal.tsx`, `EditorArea.tsx` | 785 |
| 787 | the-grid-of-groups | move | `EditorGroups.tsx`, `EditorArea.tsx` | 786 |
| 788 | the-look-of-the-search | move | `search_look.ts`, `WorkspaceSearch.tsx` | none |
| 789 | the-search-as-it-runs | move | `use_workspace_search.ts`, `WorkspaceSearch.tsx` | 788 |
| 790 | the-replace-and-its-undo | move | `use_search_replace.ts`, `WorkspaceSearch.tsx` | 789 |
| 791 | the-results-of-the-search | move | `SearchResults.tsx`, `WorkspaceSearch.tsx` | 790 |
| 792 | the-fields-of-the-search | move | `SearchFields.tsx`, `WorkspaceSearch.tsx` | 791 |
| 793 | the-line-under-the-search | move | `SearchSummary.tsx`, `WorkspaceSearch.tsx` | 792 |
| 794 | the-tree-as-rows | move | `tree_rows.ts`, `FileTree.tsx` | none |
| 795 | a-row-of-the-tree | move | `TreeRow.tsx`, `FileTree.tsx` | 794 |
| 796 | the-trees-listings | move | `use_tree_listings.ts`, `FileTree.tsx` | 795 |
| 797 | the-trees-find | move | `use_tree_find.ts`, `FileTree.tsx` | 796 |
| 798 | the-trees-find-bar | move | `TreeFindBar.tsx`, `FileTree.tsx` | 797 |
| 799 | the-registry-names-the-editors-parts | docstring | `WORKING_AGREEMENT.md`, `harness/shakeout/write_rate.ts` | 787, 793, 798 |

One builder takes them in number order. The three files do not depend on each other, but every card edits neighbouring lines of `eslint-suppressions.json`, so chains side by side would meet in a merge.

## Coverage

| Instance | Cards | Under 500 from |
| --- | --- | --- |
| `EditorArea.tsx` | 781–787 | 784 |
| `WorkspaceSearch.tsx` | 788–793 | 791 |
| `FileTree.tsx` | 794–798 | 795 |

The other 52 files of the group need no change. Each is under 500 lines (the longest is `EditorCentre.tsx`, 416), no card moves a name out of one, and each keeps its path until `window-move`:

- components: `BytesView.tsx`, `EditFollow.tsx`, `EditorCentre.tsx`, `Inspector.tsx`, `InspectorFind.tsx`, `InspectorSection.tsx`, `LinesView.tsx`, `MarkdownView.tsx`, `OpenAndActivityTabs.tsx`, `QuickOpen.tsx`, `StatusLine.tsx`, `Tab.tsx`;
- modules: `bytes_rows.ts`, `column_sizes.ts`, `editor_drawn.ts`, `editor_groups.ts`, `editor_layout.ts`, `editor_pane_state.ts`, `focused_group.ts`, `link_follow.ts`, `markdown_links.ts`, `quick_open_match.ts`, `search_rows.ts`, `selection_chip.ts`, `status_line_text.ts`, `tabs.ts`, `tree_find.ts`, `instrumentation/pixel_anchor.ts`;
- `centre/`: `centre_context.ts`, `centre_extensions.ts`, `use_find.ts`, `use_shown_file.ts`;
- `codemirror/`: `change_marks.ts`, `code_look.ts`, `find.ts`, `follow_marks.ts`, `key_bindings.ts`, `outline.ts`, `preserve_case.ts`;
- the 13 specs, in `__tests__/`, `codemirror/__tests__/` and `instrumentation/__tests__/`. None names a piece that moves.

All 55 files were read in full, 30 of them after the cards were first written. Two more homes were considered then and left as they are, because the pieces change for different reasons (rule 12):

- `InspectorFind.tsx` draws boxes and switches like those of `SearchFields.tsx`, for the find in one buffer. Their sizes and margins differ, and its switches call `find.set` with the kind of change.
- `QuickOpen.tsx` lights letters by index as `TreeRow.tsx` does, by weight and not by a background.

## The window gates of each piece, for the close of the pass

No spec mounts the three components, so the specs a card runs cover the modules beside the piece, and the window gates cover the piece itself. All are of the set `electron` in `harness/gate_index.ts`.

| Piece | Gates |
| --- | --- |
| the anchor strip | `editor_view`, `editor_layout`, `editor_tree`, `editor_left_tabs` |
| a column's frame and sizes | `editor_folds`, `editor_layout`, `editor_resize` |
| the left column | `editor_left_tabs`, `editor_view`, `editor_tree`, `editor_search`, `editor_layout` |
| the right column | `editor_inspector`, `editor_meta_pane`, `editor_folds`, `editor_layout` |
| the terminal and its sill | `editor_view`, `editor_folds`, `editor_layout`, `editor_resize`, `editor_ground`, `reveal_keys` |
| the groups | `editor_groups`, `editor_centre` |
| the search | `editor_search`, `editor_context_menu`, `editor_drag_chips`, `write_rate` |
| the tree | `editor_tree`, `editor_dots`, `editor_dots_repositories`, `editor_chips`, `editor_context_menu`, `editor_drag_chips`, `editor_follow`, `write_rate` |
| the tree's find | `editor_tree_find` |

## Gaps filled

| Gap | Filled | Ground |
| --- | --- | --- |
| A new module's lint findings | New modules carry no short name, no unhandled promise and no finding of complexity. Two kinds of finding move with the code, each with its suppression: `unbound-method`, which every reader of a store has, and `exhaustive-deps`, where a longer list would change when an effect runs | `check_dead_code.py`: "Baselines follow code"; the order of effects stays |
| Where a card's baseline change goes | an entry for each of the three files in `scripts/baselines/entries/` | `scripts/baselines/entries.py` |
| Formatting of the text in a card | each card runs `prettier --write` on its files before its checks, as the commit hook does | `scripts/format_staged.sh` in substrate |
| A new component's mount | a fold, a swap or a change of dock replaces the element of an area where React reused a bare `div` before. What stood inside it was mounted anew already, so no state, effect or attribute changes | read in the code; react.dev, "Preserving and Resetting State" |
| `useColumnSizes` and the search's hooks stand after the component's subscriptions | they keep every effect in its place | the invariants of cards 783, 789, 796 and 797 |

## Cross-package

- `web/app/App.tsx` (group `window-app`) imports `EditorArea` from `../editor/EditorArea` and `openSearch` from `../editor/WorkspaceSearch`. Both keep their names and paths.
- `harness/shakeout/write_rate.ts` (group `harness`): card 799 changes four lines of its description.
- `eslint-suppressions.json` is also changed by `window-app`, in other entries.
- `scripts/baselines/entries/`: three entries more for `app-scripts`, which `scripts/fold_entries.py` folds into the shared files.
- `window-move` renames 18 more files with the folder.
- Two descriptions of the group name files that other groups move: `search_rows.ts:5` names `daemon/workspace/search.py` (group `backend`), and `link_follow.ts:5` names `electron/main.ts` (group `electron-main`). The card that moves each file changes the line that names it (`FORM-substrate-ui.md`, "What a move takes with it"). `FileTree.tsx:12` names `daemon/workspace/routes_read.py` until card 798 rewrites its description.
- The descriptions of `Inspector.tsx`, `MarkdownView.tsx`, `OpenAndActivityTabs.tsx` and four specs name paths under `web/`, which `window-move` changes.

## Not done, and what stands in the way

- `uv run --project . python scripts/check_names.py` exits 1 at `d2914853`, before any card: substrate's `examples/fanout_review/command_line.py` has 3 abbreviated names against a baseline of 2, and `topology.py` beside it 2 against 1. The commit hook of substrate-ui runs that check, so it refuses every commit there until the baseline or those names are mended. The cards read the check for `web/editor/` only.
- The descriptions at the top of 30 other files of the group name sprints and planning documents (`git grep -lE '^// .*([Ss]print|roadmap|BLACKBOARD)' -- web/editor` lists 32 with the two that cards 793 and 798 rewrite). The plan names no such work for the window, so no card is written for it.

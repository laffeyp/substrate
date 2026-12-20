# Deck: window-app, cards 731–763

The group is `web/app/` and `web/window/` of substrate-ui, 45 files. The cards are written against `d2914853`. They cut `App.tsx`, `StudioPage.tsx` and `Dialogs.tsx` by what each piece does. The three stay at the paths they have now. Cards 764–780 are unused.

## Concerns

From the plan, pass 5, "The Electron and React layout", and `CHUNKS.md`:

1. No source file is over 500 lines. In this group: `web/app/App.tsx` 2,317, `web/window/pages/StudioPage.tsx` 719, `web/window/Dialogs.tsx` 686.
2. A component does one thing (react.dev, "Thinking in React"); the moves are *Extract Class* and *Extract Function*.
3. Comment 32, on `App.tsx`: its length, here; the folder's layout, in `window-move`.
4. Nothing the app does is lost, and no behavior changes.

## Searches

At `d2914853`, from the root of substrate-ui.

| Command | Output |
| --- | --- |
| `wc -l` over the 45 files of the group | 8,976 lines; over 500: the three above. The next longest are `window_keys.spec.ts` 400 and `RunInitialsForm.tsx` 369 |
| `npx eslint -f json` on the three files | 100 suppressed findings in `App.tsx` (76 short names, 12 of complexity, from 13 to 85), 38 in `StudioPage.tsx`, 15 in `Dialogs.tsx`, each with its line |
| A listing, by the TypeScript parser, of each name `App.tsx` imports or declares and the lines that use it | each card's import edits are worked out from it |
| `git grep -n "__vm\b" -- web` | 12 readers of the registry's global; `App.tsx` is the one whose reader this group moves |
| `git grep -nE "(stream\|picker\|panes\|chrome\|topBar\|firstRun)\.set" -- web` | only `App.tsx` writes the stores it fills, but for `firstRun.set` in `first_run.ts` |
| `git grep -nE "__substrate[A-Z]" -- harness` | the gates read eight stores; no card renames, moves or reshapes one of them |
| `git grep -n "notHeader" -- web` | two lines, both in `App.tsx`: written and never read |

Probes on small files typed in the scratch folder, to learn how TypeScript 5.9.3 behaves; each exits 0, and none supplied card text: a React component is accepted where `Pick<React.Component<object, State>, "state" \| "setState">` is asked for; a table keyed by the kind of a union is called through one cast; a `style` that spreads a `Record<string, string>` needs no assertion; an enum member is accepted for its own string literal; `.filter((one) => one !== null)` narrows; a class field that holds a table of arrows may stand before the constructor that sets what the arrows read.

### Found by reading

- `App.tsx`: the question whether a pane shows its picker is written three times (738); the rule for a pane's driver twice, here and in `app_inputs.ts` (739); the arithmetic that keeps a lit place inside its list four times, and once more in `lineStep` of `workspace_rows.ts` (750, 753, 754); the opening of a pane beside its caller twice (756); six fields only carry a value from `computeViews` to `publish` (760).
- `Dialogs.tsx`: the dialog's frame three times (731), a row of choices nine times and a slider three times (732).
- `StudioPage.tsx`: the place of a card without one of its own three times (733), the text box 16 times (735, 736).

## Modules, and the ground of each name

The form leaves these names to the cut. Each is a word the code already had for the piece.

| Module | Holds | Ground of the name | Card |
| --- | --- | --- | --- |
| `DialogFrame.tsx` | the backdrop, the panel, the two closings | `backdrop`, `panel`; `EditorColumn.tsx` is the like piece of the editor | 731 |
| `SettingsDialog.tsx` | the settings dialog | the component's name today | 732 |
| `pages/studio_canvas.ts` | where the canvas puts its drawings | `canvasGeometry`; beside `StudioCanvas.tsx` as `studio_page.ts` is beside `StudioPage.tsx` | 733 |
| `pages/StudioCanvas.tsx`, `pages/StudioForm.tsx` | what each tab draws | `studioView: "form" \| "canvas"` | 734, 736 |
| `pages/StudioInput.tsx` | the text box | the constant `input` | 735 |
| `WindowAreas.tsx` | the areas in their places | "draws the window from the areas", the description of `App.tsx`; the boundary's prop `area` | 737 |
| `app_state.ts` | the state's types and what is read from it | `AppState` | 738 |
| `pane_registry.ts` | the way to `window.__vm` | `PaneRegistry`, its type | 740 |
| `view_changes.ts` | `ViewChanges` | `VIEW_CHANGED`, `ViewChangedCause` | 741 |
| `pane_signals.ts`, `editor_signals.ts` | `PaneSignals`, `EditorSignals` | the `PANE_` and `EDITOR_` tags; the gate `pane_signals` | 742, 743 |
| `top_bar_cards.ts` | `TopBarCards` | `TOP_BAR_CARD_SET`, `noteCards` | 744 |
| `top_bar_view.ts` | `topBarView` | the method's name | 745 |
| `top_bar_controls.ts` | `TopBarControls` | "what its controls do", the description of `top_bar.ts` | 746 |
| `run_initials/control_lines.ts` | the choices of the three lines | "control lines", the description of `workspace_rows.ts` | 747 |
| `run_initials/picker_actions.ts` | `PickerActions` | "App owns the picker's state … and its actions", the description of `state/picker.ts` | 748 |
| `run_initials/stop_click.ts` | `stopClick` | `stop` | 749 |
| `run_initials/model_column.ts`, `workspace_column.ts` | `ModelColumn`, `WorkspaceColumn` | "the model column", "the workspace column", the descriptions of `model_rows.ts` and `workspace_rows.ts` | 751, 752 |
| `run_initials/picker_keys.ts` | `PickerKeys` | `wsKey`; `window_keys.ts`, `tree_keys.ts` | 753 |
| `run_initials/picker_view.ts` | `pickerView` | the method's name, the type `PickerView` | 754 |
| `run_initials/pane_picker.ts` | `PanePicker` | "the pane picker", the description of `RunInitialsForm.tsx`, whose component had that name | 755 |
| `pane_grid.ts` | `PaneGrid` | "the pane grid", the description of `tiling.ts`; the gate `pane_grid` | 756 |
| `pane_snapshots.ts` | `PaneSnapshots` | `controllerSnapshots`, `mirrorSnapshot` | 757 |
| `window_commands.ts` | `WindowCommands` | `onCommand`, `menu_commands.ts` | 758 |
| `key_actions.ts` | `KeyActions` | `KeyAction` of `window_keys.ts`, which it carries out | 759 |

`WORKING_AGREEMENT.md` names later homes for some of this (`Window.tsx`, `run_initials_form.ts`, `window_keys.ts` taking in `onKey`), from a plan that also moves the state out of `App`. The state stays in `App` here, so those names are left to that plan.

## How the parts stand to App

`App` owns the state. Each part is a class made with the host it changes (`AppHost`: `state` and `setState`, the two members of a React component it needs) and the parts it calls, all handed to its constructor (rule 18). A part that keeps nothing is a function. `App` makes them in its fields, in the order they need each other.

## The rules of `.dependency-cruiser.cjs`

- `window-only-from-entry` lets no module under `web/` but those of `web/window/` import the window. A new module that reads `open_view.ts`, `app_state.ts` or the rows therefore stands in `web/window/`. `App.tsx` is the one exception, held edge by edge in `.dependency-cruiser-known-violations.json`. Its edges go from 20 to 19: card 737 takes eleven away, and the picker's go behind one name in 755. The rule itself is not changed. At no card does another file than `App.tsx` gain an edge there. Between 749 and 752 there are 21 edges.
- `window-reads-controller-through-index`: every new module reads `web/controller/index.ts` only.
- `no-circular`: no module of `web/window/` but `boot.ts` imports `App.tsx`.

## Settings a card takes with it

Four kinds of setting change with the cards and do not count toward a card's two files, as the form's tree line does not (checklist F4):

- `eslint-suppressions.json`: `--prune-suppressions` lowers the counts of the file a piece leaves. The new modules have no entry, but for `SettingsDialog.tsx`, which takes three findings of `unbound-method` with the line that has them. `App.tsx` ends with none.
- `.dependency-cruiser-known-violations.json`, above.
- `scripts/baselines/entries/window-app.json`, new: the sizes and abbreviated names. Where a card says "the size `check_file_size.py` prints", the check prints the number that the entry must hold; the sizes the cards give are estimates.
- `scripts/dead_code_baseline.json`: card 756 takes out the entry for `PaneEvent`, which `pane_grid.ts` is the first to import from the controller's index, and card 760 the entry for `TWEAK_PROPS`.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 731 | dialog-frame | move | `DialogFrame.tsx`, `Dialogs.tsx` | none |
| 732 | settings-dialog | move | `SettingsDialog.tsx`, `Dialogs.tsx` | 731 |
| 733 | studio-canvas-geometry | move | `pages/studio_canvas.ts`, `pages/StudioPage.tsx` | 732 |
| 734 | studio-canvas | move | `pages/StudioCanvas.tsx`, `pages/StudioPage.tsx` | 733 |
| 735 | studio-input | move | `pages/StudioInput.tsx`, `pages/StudioPage.tsx` | 734 |
| 736 | studio-form | move | `pages/StudioForm.tsx`, `pages/StudioPage.tsx` | 735 |
| 737 | window-areas | move | `WindowAreas.tsx`, `App.tsx` | 736 |
| 738 | app-state | move | `app_state.ts`, `App.tsx` | 737 |
| 739 | pane-driver | fold | `app/derive/app_inputs.ts`, `App.tsx` | 738 |
| 740 | pane-registry | move | `pane_registry.ts`, `App.tsx` | 739 |
| 741 | view-changes | move | `view_changes.ts`, `App.tsx` | 740 |
| 742 | pane-signals | move | `pane_signals.ts`, `App.tsx` | 741 |
| 743 | editor-signals | move | `editor_signals.ts`, `App.tsx` | 742 |
| 744 | top-bar-cards | move | `top_bar_cards.ts`, `App.tsx` | 743 |
| 745 | top-bar-view | move | `top_bar_view.ts`, `App.tsx` | 744 |
| 746 | top-bar-controls | move | `top_bar_controls.ts`, `App.tsx` | 745 |
| 747 | control-lines | move | `run_initials/control_lines.ts`, `App.tsx` | 746 |
| 748 | picker-actions | move | `run_initials/picker_actions.ts`, `App.tsx` | 747 |
| 749 | stop-click | move | `run_initials/stop_click.ts`, `App.tsx` | 748 |
| 750 | tab-fill | finish | `run_initials/workspace_rows.ts`, `App.tsx` | 749 |
| 751 | model-column | move | `run_initials/model_column.ts`, `App.tsx` | 750 |
| 752 | workspace-column | move | `run_initials/workspace_column.ts`, `App.tsx` | 751 |
| 753 | picker-keys | move | `run_initials/picker_keys.ts`, `App.tsx` | 752 |
| 754 | picker-view | move | `run_initials/picker_view.ts`, `App.tsx` | 753 |
| 755 | pane-picker | fold | `run_initials/pane_picker.ts`, `App.tsx` | 754 |
| 756 | pane-grid | move | `pane_grid.ts`, `App.tsx` | 755 |
| 757 | pane-snapshots | move | `pane_snapshots.ts`, `App.tsx` | 756 |
| 758 | window-commands | move | `window_commands.ts`, `App.tsx` | 757 |
| 759 | key-actions | move | `key_actions.ts`, `App.tsx` | 758 |
| 760 | app-finish | finish | `App.tsx` | 759 |
| 761 | window-registry-rows | docstring | `WORKING_AGREEMENT.md` | 760 |
| 762 | gate-descriptions | docstring | `harness/shakeout/fanout_and_polls.ts`, `harness/shakeout/close_and_cancel.ts` | 756 |
| 763 | store-descriptions | docstring | `app/derive/app_inputs.ts`, `app/state/picker.ts` | 760 |

Paths without a folder are in `web/window/`; `App.tsx` is `web/app/App.tsx`. One builder takes the cards in number order: 737 to 760 each change `App.tsx`, and all but 761 to 763 share the settings above.

## Coverage

| Instance | Cards | Under 500 from |
| --- | --- | --- |
| `Dialogs.tsx` | 731, 732 | 732 |
| `StudioPage.tsx` | 733–736 | 736 at the latest |
| `App.tsx` | 737–760 | 759 |

All 45 files were read in full. Of the other 42, three change: `app/derive/app_inputs.ts` exports a function (739) and its description names the modules that use it now (763), `run_initials/workspace_rows.ts` narrows a parameter and names the arithmetic of `lineStep` as `within` (750), and the description of `app/state/picker.ts` names who works out the views (763). The other 39 need no change. Each is under 500 lines, no card moves a name out of one, and each keeps its path until `window-move`:

- `web/app/editor/`: `buffers.ts`, `centre/use_save.ts`, `save_for_send.ts`, `save_refusal.ts`. They hold the editor's buffers and saves, which no cut file touches.
- `web/app/state/`: `chrome.ts`, `panes.ts`, `shell.ts`, `stream.ts`. The stores and their types stay as they are; other modules write or read them.
- `web/window/`: `ContextMenu.tsx`, `ErrorBoundary.tsx`, `FirstRun.tsx`, `Footer.tsx`, `PanesView.tsx`, `RunInitialsForm.tsx`, `TopBar.tsx`, each one area's markup; `boot.ts`, `dialog_state.ts`, `first_run.ts`, `open_view.ts`, `session_status_look.ts`, `top_bar.ts`, `tree_keys.ts`, `window_keys.ts`, each called by the new modules by the names it has.
- `web/window/pages/`: `AssayPage.tsx`, `RecordsPage.tsx`, `records_page.ts`, `studio_page.ts`; `web/window/run_initials/model_rows.ts`.
- the 11 specs. None names a piece that moves.

## The window gates of each piece, for the close of the pass

No spec mounts `App`, Studio or a dialog, so a card runs the specs of the modules beside its piece, and the window gates cover the piece. All are in `harness/gate_index.ts`; `attach_existing`, `cli_version_picker` and `electron_menu` are its flows.

| Piece | Gates |
| --- | --- |
| the dialogs | `dialogs`, `terminal_type`, `menu_commands`, `escape_order`, `tool_output_raw`, `editor_selection_matches`, `editor_save`, `editor_status`, `editor_highlight_seen` |
| Studio | `studio_page` |
| the areas | `one_top_bar`, `view_signals`, `split_returns_to_panes`, `transcript_root_kept`, `find_counts_transcript`, `terminal_type`, `editor_view`, `fault_signals`, `page_signals` |
| the open view | `view_signals`, `split_returns_to_panes`, `editor_view`, `editor_meta_pane`, `escape_order`, `records_keys` |
| the panes' record | `pane_signals`, `run_panes`, `delegate_pane`, `trace_files`, `trace_reader`, `invariant_signals`, `window_trace_characterization` |
| the editor's record | `editor_view`, `editor_layout`, `editor_folds`, `editor_status`, `editor_two_panes`, `editor_one_session_two_panes`, `editor_left_tabs`, `editor_inspector` |
| the top bar | `one_top_bar`, `workspace_card`, `model_chip_indicator`, `driver_chip_on_resume`, `no_default_model`, `naming_sessions`, `action_signals`, `page_signals` |
| the picker | `choose_folder_starts_session`, `model_half_starts_session`, `length_tone_rows`, `ws_column_opens_down`, `ws_input_caret`, `model_down_drills`, `left_folds_parent`, `left_folds_workspace`, `cli_version_picker`, `attach_existing` |
| the grid | `pane_grid`, `split_returns_to_panes`, `run_panes`, `delegate_pane`, `close_and_cancel`, `fanout_and_polls`, `transcript_root_kept` |
| the snapshots | `language_lens_turns`, `language_lens_views`, `lens_signals`, `attach_existing`, `resume_ended_session`, `drawing_thread_free` |
| the commands | `menu_commands`, `electron_menu`, `editor_undo`, `editor_save`, `editor_find_and_close`, `editor_layout`, `editor_quick_open`, `editor_groups` |
| the keys | `key_signals`, `escape_order`, `copy_key`, `reveal_keys`, `records_keys`, `language_lens_turns`, `editor_keys`, `editor_find`, `editor_tree_find`, `editor_folds`, `editor_groups`, `editor_quick_open`, `editor_search`, `editor_context_menu_escape`, `editor_escape_interrupt`, `editor_selection_chips` |

## Gaps filled

| Gap | Filled | Ground |
| --- | --- | --- |
| Where the state stays | in `App`, whose fields keep their names; the parts change it through `AppHost` | the brief: each card moves one piece and changes no behavior. Moving the state into stores would change when the window draws |
| A new module's lint findings | new modules are written with whole names and within the complexity limit of 10, so the moved bodies are divided as they move | plan, "The code inside the files": every function a card writes meets rules 11 to 21; `eslint.config.mjs` |
| Where an edge of `App.tsx` to a new module is recorded | in the file that already holds its twenty | `WORKING_AGREEMENT.md`, the row of the window; the rule stays as it is |
| Formatting of the text in a card | each card runs `prettier --write` on its files before its checks | the commit hook formats the staged files first |
| The descriptions at the top of the cut files | rewritten by the last card of each (732, 736, 760), without sprints | `WORKING_AGREEMENT.md`, "Comments"; rule 8 |
| Data that nothing reads (`notHeader`; `expandKey` and `row` on the drawn rows) | left out as the rows move (751, 752) | rule 11: code nobody uses is deleted |
| One more component between `App` and an area | `WindowAreas` draws again whenever `App` does, as it takes new props each time | react.dev, "Render and Commit" |

## Cross-package

- `web/app/App.tsx` and the new modules import from `web/editor/`: `EditorArea`, `openSearch`, `openQuick`, `foldColumn`, `splitGroup` and others. The cards of `window-editor` keep those names and paths. Both groups change `eslint-suppressions.json`, each its own entries, so their branches may meet there in a merge.
- `WORKING_AGREEMENT.md` is changed by 679, 761 and 799, each in other rows.
- Card 762 changes two descriptions in `harness/`. Two more texts name `closePaneNow`, which is now `PaneGrid.close`: a line printed by `harness/gates/hosts/close_and_cancel_pane.ts` (line 282; group `harness`), and the description of `electron/window_host/main.ts` (line 38; group `electron-hosts`).
- `window-move` renames 27 more files with the two folders, and `.dependency-cruiser-known-violations.json` names 19 of its paths.
- `scripts/baselines/entries/window-app.json` is one entry more for `app-scripts`, which `scripts/fold_entries.py` folds.

## Not done, and what stands in the way

- The code in the cards has not been typechecked, nor read by the lint rules that need types, because no card is applied to a tree. The 27 new modules were handed as text to ESLint with the repository's rules for short names and complexity, and their declared names to `check_names.py`'s own test; neither finds anything. The first run of each card's commands is its test (E4, E5).
- The descriptions of other files of the group name sprints and planning documents. The plan names no such work for the window's TypeScript, so no card is written for it.

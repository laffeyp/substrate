# Sprint 761 — the home registry names the window's parts

```yaml
---
id: 761
status: pending
phase: 5
pass_kind: docs
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

`WORKING_AGREEMENT.md`, "Canonical home registry", names the modules that cards 731 to 760 made, and no row says that `App.tsx`, `Dialogs.tsx` or `StudioPage.tsx` holds what has left it.

## prerequisites

- 760

## context_files

- `../sdd-kit-3/AGENTS.md`, hard rule 7
- `WORKING_AGREEMENT.md`, "Tone canon" and the rows named below

## signal contract

### Emits

none

### Consumes

- the file above

### Invariants

- Only the phrases below change. Each old phrase stands once in the file.

## artifact contract

### Files created

- none

### Files modified

`WORKING_AGREEMENT.md`:

1. In the row that begins `| The window (React): open view, panes, focus, picker, dialogs, pages |`, the phrase

```
the dependency cruiser's known violations list those twenty edges until then. |
```

becomes

```
the dependency cruiser's known violations list its nineteen edges until then. It holds the window's state, puts its parts together, and after each commit has the record written and fills the stores; the rows below name the parts. |
```

2. Directly after that row, ten new rows:

```
| The window's areas in their places, and the edge at which each area's error is caught (`WindowAreas`) | `web/window/WindowAreas.tsx` | Component; no state. Emits WINDOW_FAULTED for an area. Imports the window's stylesheet. |
| The window's state, its types and what is read from it (`AppState`, `AppPane`, `Armed`, `AppHost`, `newPaneFields`, `paneOf`, `focusedPane`, `snapshotOf`, `paneTitle`, `showsBinding`, `showsPicker`, `patchPane`) | `web/window/app_state.ts` | `App` owns the state; the window's parts change it through `AppHost`. |
| The pane registry on `window.__vm`, and a pane's controller (`paneRegistry`, `controllerOf`) | `web/window/pane_registry.ts` | Reads the global `web/window/boot.ts` writes. |
| ViewChanges: what changes the open view, and each change's cause | `web/window/view_changes.ts` | Holds the cause until the commit. Emits VIEW_CHANGED, and EDITOR_KEY_REFUSED with no session. `open_view.ts` holds the transitions. |
| PaneSignals and EditorSignals: the trace's record of the panes and of the editor view | `web/window/pane_signals.ts`, `web/window/editor_signals.ts` | Emit the PANE_ tags but for pane 1's opening, and EDITOR_OPENED, EDITOR_CLOSED and EDITOR_DRAWN with its pixel anchors. |
| TopBarCards, TopBarControls and `topBarView`: the bar's two cards, what its controls do, and what it shows | `web/window/top_bar_cards.ts`, `top_bar_controls.ts`, `top_bar_view.ts` | `TopBarCards` emits TOP_BAR_CARD_SET; `topBarView` is pure. |
| PanePicker: the picker of the unbound panes, put together from its actions, its two columns, its keys and what it shows (`PickerActions`, `ModelColumn`, `WorkspaceColumn`, `PickerKeys`, `pickerView`), with the choices of its control lines | `web/window/run_initials/pane_picker.ts`, `picker_actions.ts`, `model_column.ts`, `workspace_column.ts`, `picker_keys.ts`, `picker_view.ts`, `control_lines.ts`, `stop_click.ts` | `PickerActions` emits the PICKER_ tags. `model_rows.ts` and `workspace_rows.ts` hold which rows there are. |
| PaneGrid: splitting, closing, opening beside a caller, the gutters, and the view the panes area draws | `web/window/pane_grid.ts` | Holds the next pane's id and the gutter in hand. `web/surface/tiling.ts` holds the arithmetic. |
| PaneSnapshots: the controllers' snapshots taken into the window's state | `web/window/pane_snapshots.ts` | Subscribed to `web/app/state/shell.ts` by `App`; compares by `web/app/derive/app_inputs.ts`. Opens the language lens for /language and keeps the session in the window's address. |
| WindowCommands and KeyActions: what a command of the menu and a key of the window do | `web/window/window_commands.ts`, `web/window/key_actions.ts` | One table entry for each command and each kind of action. Emit UNDO_ROUTED, EDITOR_KEY_REFUSED and KEY_ROUTED. |
```

3. The row that begins `| Dialogs: the settings, export and end-session dialogs' markup |`, whole, becomes

```
| Dialogs: which dialog is drawn, and the export and end-session dialogs' markup; the settings dialog; the frame all three stand in | `web/window/Dialogs.tsx`, `SettingsDialog.tsx`, `DialogFrame.tsx` | Window-editor M7 (was `web/app/Dialogs.tsx`). Component state only; `endSession` still acts through the registry's back-compat calls until window-editor D6. |
```

4. In the row that begins `| WindowKeys: which action a window key takes`, the phrase `window-editor W6 merges App's `onKey` into it. Pure.` becomes `` `web/window/key_actions.ts` runs the action. Pure. ``.
5. The row that begins `| RecordsPage, AssayPage, StudioPage: each page's markup |`, whole, becomes

```
| RecordsPage, AssayPage, StudioPage: each page's markup, Studio's with its form, its canvas, where the canvas puts its drawings, and its text box | `web/window/pages/RecordsPage.tsx`, `AssayPage.tsx`, `StudioPage.tsx`, `StudioForm.tsx`, `StudioCanvas.tsx`, `studio_canvas.ts`, `StudioInput.tsx` | Window-editor M7 (were `web/app/`). `AssayPage` and Studio's parts hold no state but the card in hand; `RecordsPage` holds component state. `studio_canvas.ts` is pure. |
```

6. In the row that begins `| The window's stylesheet |`, the phrase `` `App.tsx` imports it until window-editor W8. `` becomes `` `WindowAreas.tsx` imports it. ``.

### Content assertions

- `sh -c '! grep -nF "those twenty edges" WORKING_AGREEMENT.md'`
- `sh -c 'for name in WindowAreas.tsx app_state.ts pane_registry.ts view_changes.ts pane_signals.ts editor_signals.ts top_bar_cards.ts top_bar_controls.ts top_bar_view.ts pane_picker.ts pane_grid.ts pane_snapshots.ts window_commands.ts key_actions.ts SettingsDialog.tsx StudioForm.tsx; do grep -qF "$name" WORKING_AGREEMENT.md || exit 1; done'`

### Command exit codes

- `uv run --project . python scripts/check_server_refs.py` returns 0

## observation contract

Not applicable: no code changes.

## done criteria

A reader of the registry finds each new module by what it holds.

## notes

none

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] One file, one concept.

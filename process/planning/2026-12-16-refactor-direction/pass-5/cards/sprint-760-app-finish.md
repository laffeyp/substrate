# Sprint 760 — what is left of App

```yaml
---
id: 760
status: pending
phase: 5
pass_kind: architecture
---
```

Repository: substrate-ui. Every path and command is from its root.

## scope

Finish: `web/app/App.tsx` holds the window's state, puts its parts together and, after each commit, has the record written and the stores filled. Its lifecycle methods are brought to that: the six fields that only carry a value from `computeViews` to `publish` go, each method does one job, and the description at the top says what the file is. No finding of `App.tsx` is left in `eslint-suppressions.json`.

## prerequisites

- 759

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `web/app/App.tsx`, as card 759 leaves it
- `web/app/state/picker.ts`, `panes.ts`, `stream.ts`, `chrome.ts`; `web/window/top_bar.ts`; `web/surface/store.ts`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files above

### Invariants

- The order of the effects after a commit stays: the panes' record, the view's, the editor's, then the stores (picker, find, stream, panes, chrome, first run, top bar), then `PANE_DRAWN`, then what the design tool's props ask for.
- The order of the subscriptions at the start stays, and each is undone when `App` unmounts, the top bar's actions last.
- Everything the stores get is worked out before the first store is written.

## artifact contract

### Files created

- none

### Files modified

`web/app/App.tsx`:

1. The description, from line 3 to the end of the block comment before the first import, becomes

```tsx
// The window's React root. App holds the window's state and puts together the parts that change it;
// after each commit it has the trace's record written and fills the stores that the window's areas
// read. web/window/WindowAreas.tsx draws the areas.
```

2. Delete the fields `pickerViews`, `streamView`, `panesView`, `topBarVals` and `streamMatches`, and the type `Handler`.

3. Replace `componentDidMount`, whole, with

```tsx
  override componentDidMount(): void {
    this.paneSignals.noteStart(this.state.panes);
    if (new URLSearchParams(window.location.search).get("session"))
      this.paneSignals.boundBy(1, PaneBoundHow.RESTORE);
    loadSettings();
    this.followStores();
    this.paneSnapshots.apply();
    this.publish();
    this.paneSignals.noteDrawn(this.state, picker.getSnapshot().views);
    this.takeRequests();
    this.listenToWindow();
  }

  private followStores(): void {
    this.offs.push(
      settings.subscribe(() => this.forceUpdate()),
      find.subscribe(() => this.forceUpdate()),
      editorStore.subscribe(() => {
        if (this.isCommitting) this.forceUpdate();
        else flushSync(() => this.forceUpdate());
      }),
      shell.subscribe(() => this.paneSnapshots.apply()),
    );
  }

  private takeRequests(): void {
    this.offs.push(
      meta.subscribe(() => this.setState({ metaSplit: meta.getSnapshot().split })),
      setTitleOf((paneId) => {
        const pane = paneOf(this.state, paneId);
        return pane ? paneTitle(this.state, pane) : "pane-" + paneId;
      }),
      setEndSessionOpener(openEndSession),
      setOpenSession((session) => this.openSession(session)),
      firstRun.subscribe(() => {
        const { picked } = firstRun.getSnapshot();
        if (picked) patchPane(this, 1, { driver: picked });
      }),
      onCommand((command) => this.commands.run(command)),
    );
    const registry = paneRegistry();
    if (registry) this.offs.push(registry.onEvent((event) => this.paneGrid.openFor(event)));
  }

  private listenToWindow(): void {
    this.listen(
      document,
      "mousedown",
      (event) => this.topBarCards.closeFromOutside(event.target),
      true,
    );
    this.listen(window, "keydown", (event) => this.keyActions.press(event as KeyboardEvent));
    this.listen(window, "mousemove", (event) => {
      const { movementX, movementY } = event as MouseEvent;
      this.paneGrid.drag(movementX, movementY);
    });
    this.listen(window, "mouseup", () => this.paneGrid.release());
    this.listen(window, "resize", () => this.setState({ winW: window.innerWidth }));
  }

  private openSession(session: SessionRow): void {
    const registry = paneRegistry();
    if (!registry || !session.sessionId) return;
    this.paneSignals.boundBy(this.state.focused, PaneBoundHow.ATTACH);
    this.viewChanges.causedBy(ViewChangedCause.RECORDS_OPEN);
    this.setState((state) => ({
      vs: closePage(state.vs),
      panes: state.panes.map((pane) =>
        pane.id === state.focused
          ? {
              ...pane,
              unbound: false,
              ws: session.workspacePath || "",
              shape: session.workspaceShape || "flat",
              name: session.name || pane.name,
            }
          : pane,
      ),
    }));
    void registry.attachExisting(session.sessionId);
  }
```

4. Replace the method `listen`, whole, with

```tsx
  private listen(
    target: EventTarget,
    type: string,
    listener: (event: Event) => void,
    capture = false,
  ): void {
    target.addEventListener(type, listener, capture);
    this.offs.push(() => target.removeEventListener(type, listener, capture));
  }
```

5. Replace `publish` and `computeViews`, both whole, with

```tsx
  private publish(): void {
    const { state, props } = this;
    const pane = focusedPane(state);
    paneRegistry()?.setActive(pane.id);
    const snapshot = snapshotOf(state, pane.id);
    const views = this.panePicker.views();
    const record = streamOf(snapshot);
    const streamMatches = matchesIn(record);
    const grid = this.paneGrid.view(fontSize(props.transcriptFontSize ?? DEFAULT_FONT_SIZE));
    const bar = topBarView(state, pane, snapshot);
    picker.set({ views });
    find.set({ streamMatches });
    stream.set(record);
    panesStore.set({ view: grid });
    chrome.set({
      focusedPane: state.focused,
      unbound: pane.unbound,
      title: paneTitle(state, pane),
      surfaceOpen: !!pageOf(state.vs),
      editorOpen: state.vs.view === "editor",
      rateLimited: props.simulateRateLimit ?? false,
    });
    firstRun.set({ forced: props.firstRun ?? false });
    topBar.set(bar);
    this.topBarControls.actOn(pane);
  }
```

6. Replace the field `committing` and the methods `componentDidUpdate` and `didUpdate`, all whole, with

```tsx
  override componentDidUpdate(prevProps: AppProps, prevState: AppState): void {
    this.isCommitting = true;
    try {
      this.noteCommit(prevState);
      this.publish();
      this.paneSignals.noteDrawn(this.state, picker.getSnapshot().views);
      this.followProps(prevProps);
    } finally {
      this.isCommitting = false;
    }
  }

  private noteCommit(before: AppState): void {
    const { state } = this;
    this.paneSignals.noteChanges(before, state);
    this.viewChanges.noteChange(before, state);
    this.editorSignals.noteChange(before, state);
    if (editorBase(state.vs) && !snapshotOf(state, state.focused)?.sessionId)
      this.viewChanges.show("panes", ViewChangedCause.CLOSE);
    else if (state.vs.view === "editor") this.editorSignals.noteDrawn(state.focused);
  }

  private followProps(before: AppProps): void {
    const { state } = this;
    const { columns, rows, view } = this.props;
    if (
      isNewCount(columns, before.columns, state.cols) ||
      isNewCount(rows, before.rows, state.rows)
    )
      this.paneGrid.fill(columns || state.cols, rows || state.rows);
    const isMeta = view === "revealed";
    if (view && view !== before.view && isMeta !== metaBase(state.vs))
      this.viewChanges.show(isMeta ? "meta" : "panes", ViewChangedCause.TWEAK);
  }
```

   and after the field `offs` add `private isCommitting = false;`. The fields, first to last, are `state`, `offs`, `isCommitting`, `paneSignals`, `editorSignals`, `viewChanges`, `topBarCards`, `topBarControls`, `panePicker`, `paneGrid`, `paneSnapshots`, `commands`, `keyActions`; `offs` is `private readonly offs: (() => void)[] = [];`.

7. Replace the method `render`, whole, with

```tsx
  override render(): React.ReactElement {
    const { state } = this;
    const pane = focusedPane(state);
    const snapshot = snapshotOf(state, pane.id);
    return (
      <WindowAreas
        open={state.vs}
        paneId={pane.id}
        sessionId={snapshot?.sessionId ?? ""}
        workspace={snapshot?.workspacePath ?? (pane.ws || null)}
        shape={pane.shape || null}
        metaSplit={state.metaSplit}
        defaultFontSize={this.props.transcriptFontSize ?? DEFAULT_FONT_SIZE}
      />
    );
  }
```

8. Before `export class App` add

```tsx
const DEFAULT_FONT_SIZE = TWEAK_PROPS.transcriptFontSize.default;

function streamOf(snapshot: PaneView | undefined): StreamState {
  return {
    envelopes: snapshot?.rawEnvelopes ?? [],
    envelopesVersion: snapshot?.envelopesVersion ?? 0,
    topology: snapshot?.topologyGraph ?? null,
    language: snapshot?.language ?? null,
  };
}

function matchesIn({ envelopes }: StreamState): number {
  const query = findQuery();
  return query ? streamIndexFor(envelopes).matches(query) : 0;
}

const isNewCount = (asked: number | undefined, before: number | undefined, now: number): boolean =>
  !!asked && asked !== before && asked !== now;
```

9. Imports: the import from `"./state/picker"` becomes `import { picker } from "./state/picker";`; the import from `"./state/panes"` becomes `import { panes as panesStore } from "./state/panes";`; the import from `"../window/top_bar"` becomes `import { topBar } from "../window/top_bar";`; before the imports from `"../editor/"` add `import type { PaneView, SessionRow } from "../controller";`. The import of `"./state/stream"` keeps `stream` and `type StreamState`.

Settings the finish takes with it:

10. `scripts/baselines/entries/window-app.json`: under `"names"` add `"substrate-ui/web/app/App.tsx": null`.
11. `scripts/dead_code_baseline.json`: delete the object whose `"file"` is `web/app/App.tsx` and whose `"symbol"` is `TWEAK_PROPS`. `DEFAULT_FONT_SIZE` reads the constant, knip reports no export that its own file uses (`ignoreExportsUsedInFile`), and the check fails on an entry that matches nothing.

### Content assertions

- `sh -c '! grep -n "\"web/app/App.tsx\"" eslint-suppressions.json'`
- `sh -c '! grep -niE "sprint|NOTE:" web/app/App.tsx'`
- `sh -c '! grep -nE "computeViews|[^a-zA-Z]didUpdate\(" web/app/App.tsx'`
- `sh -c 'test $(wc -l < web/app/App.tsx) -lt 500'`
- `python3 -c "import json; known = json.load(open('.dependency-cruiser-known-violations.json')); assert len(known) == 19, len(known)"`

### Command exit codes

Each returns 0, in this order:

- `npx prettier --write web/app/App.tsx`
- `npx eslint --prune-suppressions web/app/App.tsx`
- `npx eslint web/app/App.tsx`
- `npm run --silent typecheck`
- `npm run --silent signals`
- `npm run --silent cycles`
- `uv run --project . python scripts/check_file_size.py`
- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_dead_code.py`
- `sh -c 'npx tsx --test web/app/__tests__/*.spec.ts web/window/__tests__/*.spec.ts'`

## observation contract

At the close of the pass: every gate that the cards 737 to 759 name, and `window_trace_characterization`, `drawing_thread_free` and `trace_files`, which read the order of what the window writes.

## done criteria

`App.tsx` is the state, the parts and the lifecycle, under 500 lines, with no suppressed finding.

## notes

The note in the block comment is the Architect's comment 32; this group of cards answers its first sentence, and `window-move` its question of the folder's layout. `TWEAK_PROPS.transcriptFontSize.default` is the 13 that the file wrote out three times. `isNewCount` is the old test of a grid prop, `changed("columns") && pc && pc !== state.cols`, written once for both props: a prop that did not change asks for nothing, even when the state has moved away from it. `picker.getSnapshot().views` is the object `publish` has just set.

## self-review checklist

- [x] Scope is one change and one property.
- [x] `context_files` covers what the builder reads.
- [x] Signal contract: none.
- [x] Artifact contract is gradable.
- [x] Observation contract names the gates.
- [x] One file, one concept.

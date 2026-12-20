---
id: 823
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 823 — the window starts in `main.tsx`

*Committed in substrate-ui.*

## scope

`src/renderer/window/boot.ts` becomes `src/renderer/main.tsx`, the entry of the window, which mounts `App`. Its body stays, but for the mount, written as an element. The checks that read the file in `window/` read it at its new place.

## prerequisites

- 821, 822 (leave `boot.ts` and the page as quoted here)
- 761 (its row names `boot.ts`)

## context_files

- `../standards/python-form.md`, rules 8, 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The app"
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `src/renderer/window/boot.ts`, `src/renderer/index.html`
- `.dependency-cruiser.cjs`, the rules `window-reads-controller-through-index` and `window-only-from-entry`
- `scripts/check_vocabulary_parity.ts`, `SCAN_PATHS`; `scripts/check_shape.py`, `WINDOW_EDITOR` and `pane_hard_coded`

## signal contract

### Emits

- none new. At the start, as before: `WINDOW_BOOTED`, then `PANE_OPENED` for pane 1; `WINDOW_FAULTED` for an error or a rejection nobody caught

### Consumes

- the files under `context_files`

### Invariants

- The order of the start stays: the record of the boot, the two listeners of faults, the registry and pane 1, the two globals `__vm` and `__vmTape`, the four loads, the session of the address, the mark for Electron, the mirror of the snapshots, the save before a send, the mount, the menu and the deep links.
- The globals, the parameters of the address and the two forms of a deep link stay.
- No module but those of `window/` and the entry imports `window/`, and nothing imports the entry.
- The vocabulary check, the rule for the controller's index and the counts of `check_shape.py` read the entry as they read `boot.ts`.

## artifact contract

### Files created

- `src/renderer/main.tsx`, by `git mv`

### Files modified

- `src/renderer/main.tsx`, `src/renderer/index.html`
- what names the entry: `.dependency-cruiser.cjs`, `scripts/check_vocabulary_parity.ts`, `scripts/check_shape.py`, and by command `knip.jsonc`, `eslint-suppressions.json`, `scripts/baselines/names.json`, `WORKING_AGREEMENT.md`, three opening texts of `src/renderer/` and two of the harness

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The counts as they stand, for the assertion below, then the move:

```
uv run --project . python scripts/check_shape.py --layer window-editor > "$TMPDIR/shape.before"
git mv src/renderer/window/boot.ts src/renderer/main.tsx
```

2. **`src/renderer/main.tsx`**, three edits.

Everything from the third line to the last import, that is, the description and the imports, becomes:

```tsx
// The window's entry. It makes the pane registry and exposes it as `window.__vm`, with pane 1 and a
// tape of the registry's last 500 events; hands each pane controller's snapshot to the window's
// store, the menu's commands to their channel and a deep link to the records; and mounts App into
// the page's #root.

import * as ReactDOMClient from "react-dom/client";
import { PaneRegistry } from "./controller";
import { ElectronSubstrateClient, releasePaneClient } from "./transport/pane_port_client";
import { mirrorSnapshot } from "./app/state/shell";
import { isMenuCommand } from "../shared/menu_commands";
import { sendCommand } from "./surface/menu_commands";
import { openSession } from "./window/pages/records_page";
import { App } from "./app/App";
import { installSaveBeforeSend } from "./app/editor/save_for_send";
import { emit as emitSignal, VOCAB_VERSION } from "./instrumentation/signal_emitter";
import {
  PaneOpenedCause,
  RecordOpenedHow,
  Signal,
  WindowFaultedSource,
} from "./vocabulary/signals.gen";
import { daemonFetch } from "./transport/daemon_requests";
```

The imports keep their order, which is the order the modules load in. The import of `react` goes, because the element below needs no name of it.

The mount, in `boot`. Old:

```tsx
  ReactDOMClient.createRoot(host).render(React.createElement(App));
```

New:

```tsx
  ReactDOMClient.createRoot(host).render(<App />);
```

Nothing else of the file changes.

3. **`src/renderer/index.html`**. Old:

```html
<script type="module" src="./window/boot.ts"></script>
```

New:

```html
<script type="module" src="./main.tsx"></script>
```

4. **`.dependency-cruiser.cjs`**, two rules. The entry stood in `window/` and was held by what holds that folder.

In `window-reads-controller-through-index`. Old:

```js
      from: { path: "^src/renderer/(window|editor|views|surface)/" },
      to: { path: "^src/renderer/controller/", pathNot: "^src/renderer/controller/index\\.ts$" },
```

New:

```js
      from: { path: "^src/renderer/((window|editor|views|surface)/|main\\.tsx$)" },
      to: { path: "^src/renderer/controller/", pathNot: "^src/renderer/controller/index\\.ts$" },
```

In `window-only-from-entry`, the comment and the two paths. Old:

```js
        "Only src/renderer/index.html and modules under src/renderer/window/ import src/renderer/window/; no other module " +
        "under src/renderer/ does.",
      severity: "error",
      from: { path: "^src/renderer/(?!window/)", pathNot: "^src/renderer/index\\.html$" },
      to: { path: "^src/renderer/window/" },
```

New:

```js
        "Only src/renderer/main.tsx and modules under src/renderer/window/ import " +
        "src/renderer/window/, and only src/renderer/index.html loads src/renderer/main.tsx.",
      severity: "error",
      from: {
        path: "^src/renderer/(?!window/|main\\.tsx$)",
        pathNot: "^src/renderer/index\\.html$",
      },
      to: { path: "^src/renderer/(window/|main\\.tsx$)" },
```

5. **`scripts/check_vocabulary_parity.ts`**, in `SCAN_PATHS`, as card 821 leaves it. Old:

```ts
  join(REPO_ROOT, "src", "renderer", "controller"),
```

New:

```ts
  join(REPO_ROOT, "src", "renderer", "main.tsx"),
  join(REPO_ROOT, "src", "renderer", "controller"),
```

6. **`scripts/check_shape.py`**, as card 821 leaves it. Old:

```python
WINDOW_EDITOR = (
```

New:

```python
WINDOW_EDITOR = (
    "src/renderer/main.tsx",
```

`ruff format` has set the tuple one name to a line in card 821: on one line it would take 108 columns.

In the check `pane_hard_coded`. Old:

```python
        ("src/renderer/window/", "src/renderer/editor/"),
```

New:

```python
        ("src/renderer/main.tsx", "src/renderer/window/", "src/renderer/editor/"),
```

7. What names the entry:

```
git grep -lzF 'src/renderer/window/boot.ts' -- . ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)harness/fixtures' ':(exclude)src/renderer/vocabulary/signals' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md' ':(exclude)gitleaks-baseline.json' |
  xargs -0 perl -pi -e 's{src/renderer/window/boot\.ts}{src/renderer/main.tsx}g unless /^\| 20\d\d-/'
perl -pi -e 's{the Electron rules \(boot\.ts\) find the bar by}{the Electron rules (window.css) find the bar by}' src/renderer/window/TopBar.tsx
perl -pi -e 's{^grep -rEn (.*) src/renderer/index\.html }{grep -rEn $1 src/renderer/index.html src/renderer/main.tsx }' WORKING_AGREEMENT.md
```

8. The format, as the commit hook gives it:

```
git add -A src
git diff HEAD --name-only -z --diff-filter=AMR -- '*.ts' '*.tsx' | xargs -0 uv run --project ../substrate python ../substrate/scripts/wrap_comments.py
git diff HEAD --name-only -z --diff-filter=AMR -- '*.ts' '*.tsx' | xargs -0 npx prettier --write --log-level warn
uv run --project . ruff format scripts/check_shape.py
git add -A src
```

### Content assertions

- `test ! -e src/renderer/window/boot.ts`
- `sh -c '! git grep -nF "window/boot.ts" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)harness/fixtures" ":(exclude)src/renderer/vocabulary/signals" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" ":(exclude)gitleaks-baseline.json" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
- `sh -c '! grep -nE "[Ss]print|PLAN-|createElement" src/renderer/main.tsx'`
- The body of the entry is what it was but for the mount, run before the commit:

```
bash -c 'test "$(diff <(git show HEAD:src/renderer/window/boot.ts | sed -n "/^function errorClass/,\$p") <(sed -n "/^function errorClass/,\$p" src/renderer/main.tsx) | grep -c "^[<>]")" -eq 2'
```

- The counts of the window's shape are those step 1 wrote, with the entry known to git: `sh -c 'uv run --project . python scripts/check_shape.py --layer window-editor | diff "$TMPDIR/shape.before" -'`
- Nothing but the page may load the entry, and the entry reads the controller by its index. Each command puts the file back, and exits 0 only when the check fails with the rule named:

```
sh -c 'cp src/renderer/views/event_time.ts "$TMPDIR/event_time.ts.kept"; printf "import \"../main\";\n" >> src/renderer/views/event_time.ts; npm run --silent cycles >"$TMPDIR/cycles.out" 2>&1; cp "$TMPDIR/event_time.ts.kept" src/renderer/views/event_time.ts; grep -q "window-only-from-entry" "$TMPDIR/cycles.out"'
sh -c 'cp src/renderer/main.tsx "$TMPDIR/main.tsx.kept"; printf "import \"./controller/stream_fold\";\n" >> src/renderer/main.tsx; npm run --silent cycles >"$TMPDIR/cycles.out" 2>&1; cp "$TMPDIR/main.tsx.kept" src/renderer/main.tsx; grep -q "window-reads-controller-through-index" "$TMPDIR/cycles.out"'
```

### Command exit codes

- `npm run build` returns 0
- `npm run test:unit` returns 0 (the vocabulary check, which finds `WINDOW_BOOTED` in the entry, and every spec)
- `npm run --silent cycles` returns 0
- `npx prettier --check src/renderer/main.tsx scripts/check_vocabulary_parity.ts` returns 0
- `uv run --project . ruff check scripts/check_shape.py` returns 0
- `uv run --project . ruff format --check scripts/check_shape.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check src/renderer/main.tsx` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `npx tsx harness/run_gates.ts --names csp_holds,page_signals,fault_signals,window_trace_characterization` returns 0, after `npm run build`

## observation contract

`window_trace_characterization` reads what the window writes from its first record on, so it holds the order of the start. `fault_signals` raises an error and a rejection in the page and reads `WINDOW_FAULTED`. `csp_holds` and `page_signals` draw the window's views and pages.

For the close of the pass: the flows `electron_menu` and `electron_deeplink`, whose commands and links the entry hands on; `new_window`; the packed app.

## rules

- The form: `main.tsx`, from `web/window/boot.ts`, mounts App. Vite's React template has the same entry.
- 8: the description says what the file does and tells no history.
- 12: `PaneRegistry`, `mirrorSnapshot`, `sendCommand`, `openSession`, `installSaveBeforeSend` and `emitSignal` are used as they are.

## done criteria

The window starts in `src/renderer/main.tsx`, nothing outside history names `boot.ts` as its entry, and the checks that held the file hold it still.

## notes

In the dev server an uncaught error's `WINDOW_FAULTED.where` names `main.tsx` where it named `boot.ts`. In a built app it names the built file, whose name does not change.

Seven opening texts tell what `boot.ts` did before an earlier change, such as how it read Ctrl+C. They name a file of the past and stay. `TopBar.tsx` said the Electron rules are in `boot.ts`; they are in `window.css`.

`boot` is one long function. It is moved and not cut: neither the plan nor the form asks for its cut, and the file is 150 lines.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] The entry and the page that loads it: one concept; the rest is what names the entry.

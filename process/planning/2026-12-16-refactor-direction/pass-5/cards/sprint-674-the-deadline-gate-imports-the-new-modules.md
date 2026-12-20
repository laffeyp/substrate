---
id: 674
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 674 — the deadline gate imports the new modules

## scope

In substrate-ui, `harness/request_deadlines.ts` and its scenes, `harness/request_deadlines_port_scenes.ts`, import each moved name from the module that holds it. Their checks do not change.

## prerequisites

- 654, 657, 660 (create or fill `host_port.ts`, `requests.ts` and `page_link.ts`)
- 672 (lists `host_port.ts` among the imports the harness may make)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `harness/request_deadlines.ts`
- `harness/request_deadlines_port_scenes.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed, skipped or changed: the edits are imports.

## artifact contract

### Files created

- `scripts/baselines/entries/electron-hosts-674.json`

### Files modified

- `harness/request_deadlines.ts`
- `harness/request_deadlines_port_scenes.ts`

### Edits

**`harness/request_deadlines.ts`**, line 45. Old:

```ts
import { NO_DEADLINE_MS } from "../electron/window_host/main";
```

New:

```ts
import { NO_DEADLINE_MS } from "../electron/window_host/page_link";
```

**`harness/request_deadlines_port_scenes.ts`**, lines 11–17. Old:

```ts
import { DaemonRequests } from "../electron/window_host/requests";
import {
  attachPane,
  attachWindow,
  type DaemonLike,
  type HostPort,
} from "../electron/window_host/main";
```

New:

```ts
import { DaemonRequests, type DaemonLike } from "../electron/window_host/requests";
import type { HostPort } from "../electron/window_host/host_port";
import { attachPane, attachWindow } from "../electron/window_host/main";
```

**`scripts/baselines/entries/electron-hosts-674.json`**, new:

```json
{
  "product_imports": {
    "add": ["electron/window_host/page_link.ts"]
  }
}
```

### Content assertions

- `sh -c '! grep -nE "electron/window_host/main\"" harness/request_deadlines.ts'`
- `grep -n "^import { attachPane, attachWindow } from \"../electron/window_host/main\";" harness/request_deadlines_port_scenes.ts`

### Command exit codes

- `npx tsc -p harness --noEmit` returns 0
- `npx eslint harness/request_deadlines.ts harness/request_deadlines_port_scenes.ts` returns 0
- `npx prettier --check harness/request_deadlines.ts harness/request_deadlines_port_scenes.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `npx tsx harness/run_gates.ts --names request_deadlines` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 21: the gate still drives the host through `attachPane` and `attachWindow`, as main's messages do.

## done criteria

Both files import the modules that hold the names, and the gate passes.

## notes

No old export goes here. `knip.jsonc` names `electron/*_host/main.ts` as an entry, so the hook `dead-code` does not report what `window_host/main.ts` exports; card 677 takes those lines out.

The opening text of `request_deadlines.ts` says that `attachPane` and `attachWindow` are in `electron/window_host/main.ts`. They are.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two code files, one concept; the entry file follows them.

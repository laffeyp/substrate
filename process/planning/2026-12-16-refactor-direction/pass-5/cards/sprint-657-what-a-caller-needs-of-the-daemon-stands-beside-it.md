---
id: 657
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 657 — what a caller needs of the daemon stands beside it

## scope

In substrate-ui, the type `DaemonLike`, the two methods of `DaemonRequests` that a link calls, moves from `electron/window_host/main.ts` to `electron/window_host/requests.ts`, beside the class it is picked from. The routing (card 658) and the page's link (card 660) both take one. `main.ts` exports it again for two harness files, until card 677.

## prerequisites

- 653 (leaves `requests.ts` under 500 lines)
- 656 (changes `main.ts`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `electron/window_host/main.ts`
- `electron/window_host/requests.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `DaemonLike` is declared once and picks the same two methods.

## artifact contract

### Files created

- none

### Files modified

- `electron/window_host/requests.ts`
- `electron/window_host/main.ts`

### Edits

**`electron/window_host/requests.ts`**, the end of the file. After the `}` that closes `export class DaemonRequests`, its last line, add one empty line and:

```ts
export type DaemonLike = Pick<DaemonRequests, "request" | "openStream">;
```

**`electron/window_host/main.ts`**, three edits.

1. Lines 195–199 at `d2914853`. Old:

```ts
const parentPort = (process as unknown as { parentPort?: ParentPortLike }).parentPort;

export type DaemonLike = Pick<DaemonRequests, "request" | "openStream">;

export const NO_DEADLINE_MS = 2 ** 31 - 1;
```

New:

```ts
const parentPort = (process as unknown as { parentPort?: ParentPortLike }).parentPort;

export const NO_DEADLINE_MS = 2 ** 31 - 1;
```

2. The imports. Old:

```ts
  sessionEventsPath,
  type RequestResult,
```

New:

```ts
  sessionEventsPath,
  type DaemonLike,
  type RequestResult,
```

3. The line card 656 left. Old:

```ts
export { ServiceLink, movedRequest, type HostPort };
```

New:

```ts
export { ServiceLink, movedRequest, type DaemonLike, type HostPort };
```

### Content assertions

- `sh -c 'test "$(git grep -hE "type DaemonLike =" -- electron | wc -l)" -eq 1'`
- `grep -n "^export type DaemonLike = Pick<DaemonRequests" electron/window_host/requests.ts`

### Command exit codes

- `npm run --silent typecheck` returns 0
- `npx tsc -p electron --noEmit` returns 0
- `npx tsc -p harness --noEmit` returns 0
- `npx eslint electron/window_host/requests.ts electron/window_host/main.ts` returns 0
- `npx prettier --check electron/window_host/requests.ts electron/window_host/main.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `npx tsx harness/run_gates.ts --names request_deadlines,search_worker_stall` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the interface a caller needs stands with the class that meets it.
- 16: one type, one home.

## done criteria

`DaemonLike` is declared in `requests.ts` alone.

## notes

`requests.ts` gains two lines and is about 468.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

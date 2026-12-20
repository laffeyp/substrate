---
id: 676
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 676 — the parser gate imports the parser's module

## scope

In substrate-ui, `harness/window_host_parsing_and_paths.ts` takes `SseParser` from `sse_parser.ts`. Its checks do not change.

## prerequisites

- 651 (creates `sse_parser.ts`)
- 673 (lists it among the imports the harness may make)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `harness/window_host_parsing_and_paths.ts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed, skipped or changed: the edit is one import.

## artifact contract

### Files created

- none

### Files modified

- `harness/window_host_parsing_and_paths.ts`

### Edits

Line 4. Old:

```ts
import { SseParser, daemonSocketPath } from "../electron/window_host/requests";
```

New:

```ts
import { daemonSocketPath } from "../electron/window_host/requests";
import { SseParser } from "../electron/window_host/sse_parser";
```

### Content assertions

- `grep -n "^import { SseParser } from \"../electron/window_host/sse_parser\";" harness/window_host_parsing_and_paths.ts`

### Command exit codes

- `npx tsc -p harness --noEmit` returns 0
- `npx eslint harness/window_host_parsing_and_paths.ts` returns 0
- `npx prettier --check harness/window_host_parsing_and_paths.ts` returns 0
- `npm run --silent cycles` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `npx tsx harness/run_gates.ts --names window_host_parsing_and_paths` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 21: the gate uses what a caller uses, and no check changes.

## done criteria

The gate imports the parser from its module and passes.

## notes

It is the last importer of a moved name by its old path; card 677 closes those of the window host. Until then `requests.ts` exports `SseParser` with no importer. The hook `dead-code` passes over it, because `requests.ts` uses the name itself (`ignoreExportsUsedInFile` in `knip.jsonc`).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

---
id: 681
status: pending
phase: 5
pass_kind: docs
---

# Sprint 681 — the page's transport names the link it speaks to

## scope

In substrate-ui, the opening texts of `web/transport/pane_port_client.ts` and `web/transport/window_link.ts` each name the file of the window host that answers them. That file is `electron/window_host/page_link.ts` since card 660; each says `main.ts`.

## prerequisites

- 660 (creates `page_link.ts`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `web/transport/pane_port_client.ts`, lines 1–20
- `web/transport/window_link.ts`, lines 12–30

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- No line of code changes.

## artifact contract

### Files created

- none

### Files modified

- `web/transport/pane_port_client.ts`
- `web/transport/window_link.ts`

### Edits

**`web/transport/pane_port_client.ts`**, line 7. Old:

```ts
// on the pane's MessagePort; the window host (electron/window_host/main.ts) carries it to the
```

New:

```ts
// on the pane's MessagePort; the window host (electron/window_host/page_link.ts) carries it to the
```

**`web/transport/window_link.ts`**, line 23. Old:

```ts
// of `events`, `retry`, `id` and a last `ended` (electron/window_host/ main.ts). It tells the
```

New:

```ts
// of `events`, `retry`, `id` and a last `ended` (electron/window_host/page_link.ts). It tells the
```

### Content assertions

- `sh -c '! grep -nE "window_host/ ?main\.ts" web/transport/pane_port_client.ts web/transport/window_link.ts'`
- `bash -c 'diff <(git show d2914853:web/transport/pane_port_client.ts | grep -v "^//") <(grep -v "^//" web/transport/pane_port_client.ts) && diff <(git show d2914853:web/transport/window_link.ts | grep -v "^//") <(grep -v "^//" web/transport/window_link.ts)'`

### Command exit codes

- `npm run --silent typecheck` returns 0
- `npx prettier --check web/transport/pane_port_client.ts web/transport/window_link.ts` returns 0
- `npx eslint web/transport/pane_port_client.ts web/transport/window_link.ts` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: the text says what is so.

## done criteria

Neither file names the window host's entry as what answers it.

## notes

Both files are the group window-move's, which starts after this one and moves them whole.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

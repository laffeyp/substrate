---
id: 695
status: pending
phase: 5
pass_kind: docs
---

# Sprint 695 — the menu and the preload script say what they are

*Committed in substrate-ui.*

## scope

`src/main/menu.ts` and `src/preload/index.ts` each open with what the file is and the facts a reader needs. Neither tells which sprint wrote it. No line of code changes.

## prerequisites

- 691 (puts both files where they are)

## context_files

- `../standards/python-form.md`, rule 8
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `src/main/menu.ts`, `src/preload/index.ts`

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

- `src/main/menu.ts`
- `src/preload/index.ts`

### Edits

1. **`src/main/menu.ts`**. The comment after the two licence lines, from the line that names the file's path to `// would compete with the renderer's handler for the same press.`, becomes:

```ts
// The macOS menu bar. An item that carries a command sends `menu:<command>` to the focused window,
// whose preload script hands it to the page; the other items use Electron's built-in roles.
//
// One owner per key. The renderer's keydown owns ⌘M, ⌘, ⌘D, ⌘E, ⌘F and ⌘3; the menu owns ⌘N, ⌘O,
// ⌘S, ⌘W, ⇧⌘W, ⌘Z, ⇧⌘Z and ⌃⌘F. ⌘M toggles Meta, so Minimize carries no key. Meta, Assays and
// Settings… carry no accelerator: on macOS Electron cannot show a key without registering it
// (registerAccelerator is Linux/Windows only), and a registered one would compete with the
// renderer's handler for the same press.
```

2. **`src/preload/index.ts`**. The comment after the two licence lines, from the line that names the file's path to `// the renderer.`, becomes:

```ts
// The preload script: what the sandboxed page may reach of the app, as `window.native`. It hands on
// the menu's commands, the deep links and the ports main posts, and sends the page's records and
// asks to main.
//
// Under `sandbox: true` it can require only `electron` and Electron's small allowlist, no Node
// built-in module and no module of the project. The menu's words are therefore imported as a type
// and spelled out here. `contextBridge.exposeInMainWorld` is the only way to reach the page.
```

3. The format, as the commit hook gives it:

```
uv run --project ../substrate python ../substrate/scripts/wrap_comments.py src/main/menu.ts src/preload/index.ts
npx prettier --write --log-level warn src/main/menu.ts src/preload/index.ts
```

### Content assertions

- `sh -c '! grep -nE "[Ss]print|card lists" src/main/menu.ts src/preload/index.ts'`
- The code is the same, run before the commit:

```
bash -c 'for file in src/main/menu.ts src/preload/index.ts; do diff <(git show "HEAD:$file" | grep -v "^//") <(grep -v "^//" "$file") || exit 1; done'
```

### Command exit codes

- `npx tsc -p src --noEmit` returns 0
- `npx eslint src/main/menu.ts src/preload/index.ts` returns 0
- `npx prettier --check src/main/menu.ts src/preload/index.ts` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check src/main/menu.ts src/preload/index.ts` returns 0
- `npx tsx harness/run_gates.ts --names menu_commands_agree` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: the opening text says what the file does and tells no history.

## done criteria

Each file opens with what it is, and its facts are those of the code below it.

## notes

The text of the preload script called it a placeholder that later sprints would grow. They have: it carries the menu's commands, the deep links, the ports, the records and three asks.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

---
id: 824
status: pending
phase: 5
pass_kind: functional
---

# Sprint 824 — substrate's hook reads the window's source where it is

*Committed in substrate.*

## scope

The status-literal gate of `.githooks/pre-commit` reads the window's source in `../substrate-ui/src/renderer`, where card 821 puts it.

## prerequisites

- 821, built in the `substrate-ui` that stands beside this repository
- 161 (changes another line of the hook)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `.githooks/pre-commit`, lines 56–61
- `scripts/check_status_literals.sh`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The gate reads the files it read: the Python at the top of substrate-ui, its `scripts/`, and the window's source.

## artifact contract

### Files created

- none

### Files modified

- `.githooks/pre-commit`

### Edits

1. **`.githooks/pre-commit`**. Old:

```bash
[ -d ../substrate-ui ] && UI_SRC="$(ls ../substrate-ui/*.py) ../substrate-ui/scripts ../substrate-ui/web"
```

New:

```bash
[ -d ../substrate-ui ] && UI_SRC="$(ls ../substrate-ui/*.py) ../substrate-ui/scripts ../substrate-ui/src/renderer"
```

### Content assertions

- `sh -c '! grep -n "substrate-ui/web" .githooks/pre-commit'`
- `test -d ../substrate-ui/src/renderer`

### Command exit codes

- `bash -n .githooks/pre-commit` returns 0
- `bash scripts/check_status_literals.sh ../substrate-ui/scripts ../substrate-ui/src/renderer` returns 0

## observation contract

The gate finds a planted literal in the folder the hook names. The command writes its file in a temporary folder of the same shape, and exits 0 only when the gate exits 1:

```
sh -c 'planted="$(mktemp -d)"; mkdir -p "$planted/src/renderer"; printf "const isOver = status === \"ended\";\n" > "$planted/src/renderer/planted.ts"; bash scripts/check_status_literals.sh "$planted/src/renderer" >/dev/null; code=$?; rm -r "$planted"; test "$code" -eq 1'
```

## done criteria

The hook names a folder that exists, and the gate reads the window's source in it.

## notes

The gate sends the errors of `grep` to `/dev/null`, so a folder that is gone leaves it passing on nothing. The form asks that a move leave no check so ("What a move takes with it", which names this hook).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.

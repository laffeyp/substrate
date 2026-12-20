---
id: 075
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 075 — the codes are on for the tools

## scope

`pyproject.toml` sets no code aside for `src/substrate_tools/`.

## prerequisites

- 062, 066, 067, 070, 072 (mend the eleven findings)
- 073, 074 (the last modules of the package)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `pyproject.toml`, as card 061 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No other ignore changes.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

The line goes:

```toml
"src/substrate_tools/**" = ["ANN401"]
```

### Content assertions

- `sh -c '! grep -n "^\"src/substrate_tools" pyproject.toml'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools src/substrate/tools` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,INP001,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 src/substrate_tools src/substrate/tools` returns 0

## observation contract

None; the card changes no behavior.

## rules

- the standard's "Tooling": the step that mends the last module of a folder takes its ignore out.

## done criteria

A new finding in the package fails the commit hook.

## notes

The old alias `ToolCancelled` is an assignment and not a class, so `N818` does not find it. It stands until pass 6 with the other names without `Error`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

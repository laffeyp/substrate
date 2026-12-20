---
id: 360
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 360 — the codes are on for the command line and the examples

## scope

In `pyproject.toml` the ignore for `src/substrate/cli/` goes, and the one for `src/substrate/examples/` names only `ANN401`, which the three modules that stay still break. The contract between examples reports again an ignored import that no example makes.

## prerequisites

- 012 (writes the contract)
- 045 to 055 (finish the command line)
- 109, 118, 125, 132, 139, 226 (modules that make each of the five ignored imports)
- 359 (the last removal)

## context_files

- `../standards/python-form.md`, "Tooling"
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Tooling, as installed"
- `pyproject.toml`, as card 012 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No code is turned off, and no contract loses a module.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

**`pyproject.toml`**, in `[tool.ruff.lint.per-file-ignores]`. Old:

```toml
"src/substrate/cli/**" = ["ANN401", "SLF001", "FBT001"]
"src/substrate/conformance/**" = ["ANN401"]
"src/substrate/evaluation/**" = ["ANN401"]
"src/substrate/examples/**" = ["S101", "ANN401", "SLF001", "FBT001"]
```

New:

```toml
"src/substrate/conformance/**" = ["ANN401"]
"src/substrate/evaluation/**" = ["ANN401"]
"src/substrate/examples/**" = ["ANN401"]
```

**`pyproject.toml`**, the end of the last contract, as card 012 writes it. Old:

```toml
  "examples.** -> examples.conversation.**",
]
unmatched_ignore_imports_alerting = "none"
```

New:

```toml
  "examples.** -> examples.conversation.**",
]
```

### Content assertions

- `sh -c '! grep -nE "src/substrate/cli/|unmatched_ignore_imports_alerting|^\"examples" pyproject.toml'`
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate/cli src/substrate/__main__.py examples`

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check .` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 14, 15 and 16: `FBT001`, `SLF001` and `ANN401` hold the command line and the examples to them.

## done criteria

The third line of the pass's gate holds, and no ignore hides a finding of it.

## notes

ruff over the three modules that stay finds 13 `ANN401` and none of the other three codes. The modules are the deprecated form and go in pass 5; the plan keeps their ignore until then.

Card 012 set `unmatched_ignore_imports_alerting` to `none` because no example existed yet. Its default is `error`. A probe ran import-linter 2.11 over the example modules the cards quote, 134 files, without the setting: the contract is kept, so each of the five imports is made.

The other contracts name `substrate.examples`, which stays until pass 5, so they do not change. `ruff check .` runs on the whole tree because the card changes what it reports.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

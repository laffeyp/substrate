---
id: 016
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 016 — `N818` is on for the shared errors and the record's

## scope

`pyproject.toml` no longer ignores `N818` for `src/substrate/exceptions.py` and `src/substrate/record/exceptions.py`, and ruff finds nothing in either.

## prerequisites

- 001, 002 (rename the classes `N818` finds)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `pyproject.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The three other `N818` ignores of errors modules stay until their classes are renamed.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

**`pyproject.toml`**, lines 181–184. Old:

```toml
# These errors modules hold public names without the Error suffix until they are renamed.
"src/substrate/exceptions.py" = ["N818"]
"src/substrate/record/exceptions.py" = ["N818"]
"src/substrate/producer/exceptions.py" = ["N818"]
```

New:

```toml
# These errors modules hold public names without the Error suffix until they are renamed.
"src/substrate/producer/exceptions.py" = ["N818"]
```

### Content assertions

- `sh -c '! grep -nE "substrate/(record/)?exceptions.py\" = " pyproject.toml'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 6: ruff holds the names to the `Error` suffix.

## done criteria

Ruff checks both modules for `N818` and finds nothing.

## notes

The lines for `producer/`, `models/` and `tools/` go with the cards of `parts` and `callers` that rename those classes; the last of them takes the comment too.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

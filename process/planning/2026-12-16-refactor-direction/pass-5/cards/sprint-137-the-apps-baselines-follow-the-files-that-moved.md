---
id: 137
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 137 — the app's two baselines follow substrate's files that moved

*Committed in substrate-ui.*

## scope

`scripts/baselines/names.json` and `scripts/baselines/private_imports.json` of substrate-ui name the files of substrate where line D of `BUILD-ORDER.md` leaves them, so that the app's commit hook passes.

## prerequisites

- 001–029, 061–085, 111–115, 1124, 1125, 117–133, 1126, 1127 and 135–136 (every active card that moves or rewrites a file of substrate before this one)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-5/CHUNKS.md` of substrate, "Settings"
- `scripts/check_names.py`
- `scripts/check_private_imports.py`
- `scripts/baselines/private_imports.json`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of a file of substrate-ui changes in either baseline.
- Neither gate changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/baselines/names.json`
- `scripts/baselines/private_imports.json`

### Edits

Run from the root of substrate-ui, whose sibling `../substrate` holds the cards named above.

1. **`private_imports.json`**, line 16. Old:

```json
  "substrate/src/substrate/models/ollama/connection.py": 1,
```

New:

```json
  "substrate/src/substrate_language_models/ollama/connection.py": 1,
```

2. **`names.json`**. The gate's own count of each file of substrate replaces the lines that begin with `substrate/`; the app's lines are written back as they are:

```
PYTHONPATH=scripts uv run --project . python -c '
import json
import check_names as gate
held = json.loads(gate.BASELINE.read_text(encoding="utf-8"))
counts = {path: count for path, count in held.items() if not path.startswith("substrate/")}
for path in gate.source_files():
    if path.parts[0] == "substrate" and gate.findings(path):
        counts[path.as_posix()] = len(gate.findings(path))
gate.BASELINE.write_text(json.dumps(counts, indent=2, sort_keys=True) + "\n", encoding="utf-8")
'
```

### Content assertions

- `sh -c '! git diff -U0 scripts/baselines | grep -E "^[-+] " | grep -v "\"substrate/"'`
- `sh -c '! grep -nE "substrate/(src/substrate/(cli|testing_support|tools|models)|tests/(cli|conformance|tools|models))/" scripts/baselines/names.json scripts/baselines/private_imports.json'`
- `grep -q '"substrate/src/substrate_command_line/interpreter.py": 2' scripts/baselines/names.json`
- `grep -q '"substrate/src/substrate_testing/tool_arguments.py": 1' scripts/baselines/names.json`

### Command exit codes

- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the count comes from the gate that reads it.

## done criteria

The three gates of the app that read the files of substrate pass on the tree that stage 1 leaves.

## notes

`CHUNKS.md` asks for these lines in the step that moves the files. Cards 014, 061, 112 and 113 move them, and cards between change their counts, so one card at the end of stage 1 writes them once.

Five of the lines were of this group's files: `cli/interpreter.py` (2), `testing_support/background_task_start.py` (1), `testing_support/tool_arguments.py` (9), `tests/cli/test_command_line.py` (19) and `tests/cli/test_failure_surfacing.py` (8). Two are left, with 2 and 1: `own_interpreter_env` with its parameter, and `cancel_ctx`, three names the app calls.

A name with an abbreviation in a module the cards write raises a count. A rise is taken here, because this card judges no name.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

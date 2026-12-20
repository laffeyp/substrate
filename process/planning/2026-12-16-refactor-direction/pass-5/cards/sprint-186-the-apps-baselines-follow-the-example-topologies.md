---
id: 186
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 186 — the app's two baselines follow the example topologies

*Committed in substrate-ui.*

## scope

`scripts/baselines/names.json` and `scripts/baselines/private_imports.json` of substrate-ui name the files of substrate where cards 161 to 185 leave them, so that the app's commit hook passes.

## prerequisites

- 137 (writes both baselines for the cards before this group)
- 161–179, 1141, 1142, 181–185 (every active card of the group; 180 is superseded)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-5/cards/sprint-137-the-apps-baselines-follow-the-files-that-moved.md` of substrate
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

1. **`private_imports.json`**. The line goes, because card 166 tests the drafter on the record:

```json
  "substrate/tests/topologies/coding_flow/test_coding_flow_drafter_failure.py": 1
```

It is the last of its object, so the comma at the end of the line above it goes too.

2. **`names.json`**, by the command of card 137:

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
- `sh -c '! grep -nE "substrate/(examples|tests/examples|tests/topologies)/" scripts/baselines/names.json scripts/baselines/private_imports.json'`
- `python3 -c 'import json; json.load(open("scripts/baselines/private_imports.json"))'`

### Command exit codes

- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the count comes from the gate that reads it.

## done criteria

The three gates of the app that read the files of substrate pass on the tree this group leaves.

## notes

`CHUNKS.md` asks for these lines in the step that moves the files. Twelve cards move or rewrite them, so one card at the end writes them once, as card 137 does for stage 1. Between 161 and this card the app's hook fails on its gate for names. No card of this group commits in substrate-ui before it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

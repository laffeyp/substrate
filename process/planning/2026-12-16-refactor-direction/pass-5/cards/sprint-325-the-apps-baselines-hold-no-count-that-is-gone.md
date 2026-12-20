---
id: 325
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 325 — the app's baselines hold no count that is gone

*Committed in substrate-ui. It runs after card 350.*

## scope

`scripts/baselines/names.json` and `scripts/baselines/private_imports.json` of substrate-ui hold what the files of substrate still have once its scripts and tests are mended, so that a name mended there cannot come back unseen.

## prerequisites

- 186 (writes both baselines for the cards before this group)
- 301–324, 331–350 (every card that mends a script or a test of substrate; 350 also changes a line of `names.json` by hand)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-5/cards/sprint-186-the-apps-baselines-follow-the-example-topologies.md` of substrate
- `scripts/check_names.py`
- `scripts/check_private_imports.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- In either baseline, no line changes of a file of substrate-ui, or of `research/` or `src/` of substrate. Neither gate changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/baselines/names.json`
- `scripts/baselines/private_imports.json`

### Edits

Run from the root of substrate-ui, whose sibling `../substrate` holds the cards named above. It is the command of card 186, for both gates, and for the scripts and the tests of substrate alone:

```
PYTHONPATH=scripts uv run --project . python -c '
import json
import check_names, check_private_imports
mended = ("substrate/scripts/", "substrate/tests/")
for gate in (check_names, check_private_imports):
    held = json.loads(gate.BASELINE.read_text(encoding="utf-8"))
    counts = {path: count for path, count in held.items() if not path.startswith(mended)}
    for path in gate.source_files():
        if not path.as_posix().startswith(mended) or (gate is check_private_imports and path.suffix != ".py"):
            continue
        if found := gate.findings(path):
            counts[path.as_posix()] = len(found)
    gate.BASELINE.write_text(json.dumps(counts, indent=2, sort_keys=True) + "\n", encoding="utf-8")
'
```

### Content assertions

- No count of a script or a test of substrate grows, and no other count changes:

```
python3 -c '
import json, subprocess
for name in ("names", "private_imports"):
    path = f"scripts/baselines/{name}.json"
    before = json.loads(subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True, text=True, check=True).stdout)
    after = json.load(open(path))
    for file in before.keys() | after.keys():
        if file.startswith(("substrate/scripts/", "substrate/tests/")):
            assert after.get(file, 0) <= before.get(file, 0), file
        else:
            assert after.get(file) == before.get(file), file
'
```

- `sh -c '! grep -nE "substrate/(scripts|tests/(bus|producer|route|termination|topology|trigger|view|predicate|scripts))/|test_event_types" scripts/baselines/names.json scripts/baselines/private_imports.json'`

### Command exit codes

- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the counts come from the gates that read them.

## done criteria

Neither baseline names a file that cards 301 to 324 mend.

## notes

Both gates fail only when a count grows or a file is gone. Cards 301 to 324 and 331 to 349 make no count grow and move no file that has a line, and card 350, which moves one, changes its line itself. Card 264 makes a new function in `research/swebench/workspace.py` without adding to that file's count, which stays 1. So neither this group nor the research cards make the gates refuse a commit in substrate-ui before this card.

The lines of `research/` stay as they are, `workspace.py` among them. Where a research card mends a name, its line holds more than is left, and the gates pass.

Card 350 puts its line after the one of `tests/event/test_event_types.py`, which this card takes out; so this one is the later of the two.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

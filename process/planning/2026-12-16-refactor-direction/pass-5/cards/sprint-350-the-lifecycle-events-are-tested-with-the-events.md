---
id: 350
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 350 — the lifecycle events are tested with the events

*Committed in substrate, and its one line of a baseline in substrate-ui.*

## scope

`test_lifecycle_structs.py` moves from `tests/runtime/` to `tests/event/`, the folder of the area whose module it tests, `event/lifecycle.py`.

## prerequisites

- 348 (the last card that changes the file, and names it at its old path)
- 186 (the last card before this one that writes the app's baseline)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/runtime/test_lifecycle_structs.py`, as card 348 leaves it
- `scripts/baselines/names.json` of substrate-ui

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The file moves without a change to its text.

## artifact contract

### Files created

- `tests/event/test_lifecycle_structs.py`, by the move

### Files modified

- `tests/runtime/test_lifecycle_structs.py`, moved
- `scripts/baselines/names.json` of substrate-ui, one line

### Edits

1. From the root of substrate:

```
git mv tests/runtime/test_lifecycle_structs.py tests/event/test_lifecycle_structs.py
```

2. In `../substrate-ui/scripts/baselines/names.json`, this line goes:

```json
  "substrate/tests/runtime/test_lifecycle_structs.py": 2,
```

and this one stands after the line of `substrate/tests/event/test_event_types.py`:

```json
  "substrate/tests/event/test_lifecycle_structs.py": 2,
```

### Content assertions

- `test -f tests/event/test_lifecycle_structs.py`
- `test ! -e tests/runtime/test_lifecycle_structs.py`
- `sh -c '! git grep -n "runtime/test_lifecycle_structs" -- ":!process"'`
- `sh -c '! grep -n "runtime/test_lifecycle_structs" ../substrate-ui/scripts/baselines/names.json'`
- `python3 -c 'import json; held = json.load(open("../substrate-ui/scripts/baselines/names.json")); assert held["substrate/tests/event/test_lifecycle_structs.py"] == 2'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/event/test_lifecycle_structs.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/event/test_lifecycle_structs.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/event/test_lifecycle_structs.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/event tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 10: `tests/<area>/` mirrors the package, and a test goes with the module it tests.

## done criteria

Every test of `event/lifecycle.py` that stood in `tests/runtime/` stands in `tests/event/`.

## notes

Nothing in substrate names the file by its path but plans and records under `process/`, which stay as they are. It reads no path of its own and imports no other test, so the move changes no line of it.

The app's gate on abbreviated names holds the file by path and fails for one that is gone. The two names it counts are `_REF` and `_REF_DICT`, which card 348 keeps.

This card and writer a's do not meet. When it was written, no card of 301 to 316 named `tests/event/`, and writer a says that their cards touch no file of `tests/runtime/`. `tests/event/` holds no file of this name.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file moved and the one line that names it, one concept.

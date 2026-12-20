---
id: 183
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 183 — the tests read a record with the example topologies' own reader

## scope

`tests/support/recorded_events.py` goes, because `example_topologies/recorded_events.py` holds the same function. Every test that imported `recorded` from the first imports it from the second.

## prerequisites

- 165, 169, 170, 173, 175, 1141, 182 (the last cards that write an import of the old module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/support/recorded_events.py`
- `example_topologies/recorded_events.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No test changes but for the one import.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/recorded_events.py`, removed
- every test that imports it, by the command below

### Edits

Run from the root of the repository:

```
git grep -lz 'tests\.support\.recorded_events' -- 'tests/*.py' |
  xargs -0 perl -pi -e 's/^from tests\.support\.recorded_events import recorded$/from example_topologies.recorded_events import recorded/'
git rm tests/support/recorded_events.py
```

### Content assertions

- `sh -c '! git grep -n "support.recorded_events" -- "*.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" tests/example_topologies tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: the two functions were alike but for the name of a parameter, and change for one reason: how an event is recorded.

## done criteria

One function reads the events of one type from a record.

## notes

Only the tests of the example topologies used the helper. They give both arguments by place, so the parameter's name, `record` where it was `root`, changes no call.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file removed and one command, one concept.

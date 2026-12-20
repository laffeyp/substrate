---
id: 581
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 581 — a missing builder is told by name that it is a composite's

*Committed in substrate-ui.*

## scope

`NoBuilderError` in `topologies/session/exceptions.py` takes `composite` by name alone. With this card no code of the standard finds anything in that file.

## prerequisites

- 425 (makes the file and the name)

## context_files

- `../standards/python-form.md`, rule 14
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/exceptions.py`, as card 425 leaves it
- `launch/one_shot_runs.py`, its two callers
- `tests/orchestration/vocabulary/test_refusals.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both texts stay, and `composite` is false when it is not given.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/exceptions.py`

### Edits

Old:

```python
    def __init__(self, name: str, composite: bool = False) -> None:
```

New:

```python
    def __init__(self, name: str, *, composite: bool = False) -> None:
```

### Content assertions

- `grep -q "def __init__(self, name: str, \*, composite: bool = False)" topologies/session/exceptions.py`

### Command exit codes

- `uv run --project . ruff check topologies/session/exceptions.py` returns 0
- `uv run --project . ruff format --check topologies/session/exceptions.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/exceptions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/exceptions.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/orchestration/vocabulary tests/orchestration/applications/test_one_shot_runs_report.py tests/test_server_topology_run_225a.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_refusals.py` reads both texts.

## rules

- 14: no boolean is given by place.

## done criteria

`FBT001` finds nothing in the file.

## notes

The one caller in the app that gives the argument, and the one test, name it already.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

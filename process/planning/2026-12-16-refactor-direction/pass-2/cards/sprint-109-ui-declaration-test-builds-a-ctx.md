---
id: 109
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 109 — substrate-ui's declaration test builds a Ctx

## scope

In `../substrate-ui`, `tests/orchestration/session/test_scripted_session_declaration.py` fires a registered Trigger with a `Ctx` built from an `Event`, not with a raw context it makes up.

## prerequisites

- 098 (a registered Predicate and input take a `Ctx`) and 100 (`Ctx` has its one constructor), and every substrate card of this pass that the deck orders before this one
- 038, 041, 042, 039 (of `events`, in that order; the commits before this one in that worktree)

## where this card runs

This card changes one file in `../substrate-ui` and is built and committed in that worktree, on its branch `pass2`, after the substrate cards. From the root of the substrate worktree:

```sh
cd ../substrate-ui
git branch --show-current
git status --short
test -d node_modules || npm ci
bash scripts/install-local-substrate.sh
```

The second command prints `pass2` and the third prints nothing; otherwise stop. The last one installs the substrate of `../substrate` as it stands: substrate-ui runs on an installed copy, not on the source. The commit hook needs `node_modules`. Every command below runs in `../substrate-ui`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §4 and gate 6
- `WORKING_AGREEMENT.md`, "Build and verification commands"
- `tests/orchestration/session/test_scripted_session_declaration.py`
- `tests/orchestration/fixtures/session_ci_topology.py`, lines 128–140
- `../substrate/src/substrate/trigger/context.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No assertion changes, and no file outside `tests/` changes.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/tests/orchestration/session/test_scripted_session_declaration.py`

### Edits

**`tests/orchestration/session/test_scripted_session_declaration.py`**, line 11. Old:

```python
from substrate import PerEvent, Topology, Registration
```

New:

```python
from substrate import Ctx, Event, PerEvent, Registration, Topology
```

**`tests/orchestration/session/test_scripted_session_declaration.py`**, lines 43–47. Old:

```python
def _fire(reg: Registration, kind: str, payload: dict[str, Any]) -> tuple[bool, Any]:
    (t,) = [t for t in reg.triggers if t.id == SessionTriggerId.DRIVER_STEPPER_ON_RETURNED]
    ev = type("E", (), {"kind": kind, "payload": payload, "seq": 1, "producer": None})()
    ctx = type("C", (), {"event": ev, "views": {}, "staged": {}})()
    return t.predicate(ctx), (t.input_builder(ctx) if t.predicate(ctx) else None)  # type: ignore[arg-type]
```

New:

```python
def _fire(reg: Registration, kind: str, payload: dict[str, Any]) -> tuple[bool, Any]:
    (trigger,) = [t for t in reg.triggers if t.id == SessionTriggerId.DRIVER_STEPPER_ON_RETURNED]
    event = Event(seq=1, kind=kind, schema=f"{kind}@1", producer=None, t=0.0, payload=payload)
    context = Ctx(event, trigger.on, {}, {})
    if not trigger.predicate(context):
        return False, None
    return True, trigger.input_builder(context)
```

### Content assertions

- `sh -c '! grep -n "type(\"" tests/orchestration/session/test_scripted_session_declaration.py'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/session/test_scripted_session_declaration.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/session/test_scripted_session_declaration.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_scripted_session_declaration.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add tests/orchestration/session/test_scripted_session_declaration.py
git commit -m "pass 2, card 109: the declaration test fires its Trigger with a Ctx"
```

## observation contract

None; the card changes no behavior.

## rules

- 16: the test builds the real types, `Event(…)` and `Ctx(event, trigger.on, {}, {})`, so the `type: ignore` goes.
- 21: it replaces none of the library's own pieces; it fires the Trigger with what `Firing` gives it.

## done criteria

The test passes on the new substrate.

## notes

Form §4 names this test as one of the two outside the library that build a context, and gate 6 lets it change. It makes an object with `event`, `views` and `staged` and calls `t.predicate` with it. That worked because the registered Predicate was a wrapper which built the `Ctx`. The registered Predicate is now the Trigger's own `when`, as form §4 has it, and reads `c.event.turn_index`, which the made-up event does not have. The test of a removed form changes, as the tests of `from_envelope` did.

`trigger.on` is `Returned`, the first of the Trigger's two event types, so a `Park` payload is decoded as a `Returned`, with its extra field left out, as it is in a run.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

---
id: 446
status: pending
phase: 5
pass_kind: functional
---

# Sprint 446 — the session passes no baseline

*Committed in substrate-ui.*

## scope

The session topology passes no `baseline`; `SessionStarted` alone records it. The two topologies that add a scripted driver to a session, `ci_session_topology` and `parked_session_topology`, pass neither `baseline` nor `external`, and their driver listens to `Returned` alone.

## prerequisites

- 407, 409 (change the imports of the two files)
- 444, 445

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "`Topology.baseline`"
- `topologies/session/topology_definition.py`, as card 444 leaves it
- `tests/orchestration/fixtures/session_ci_topology.py`
- `scripts/gen_parked_session_record.py`
- `tests/orchestration/prompts/test_environment_baseline.py`

## signal contract

### Emits

- none; the field `baseline` of `substrate.RunStarted` is empty in a session's record

### Consumes

- the files under `context_files`

### Invariants

- `SessionStarted.baseline`, the prompt's baseline and the Structure page stay as they are.
- `parked_session.record` is not written again.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/topology_definition.py`, one line
- `tests/orchestration/fixtures/session_ci_topology.py`
- `scripts/gen_parked_session_record.py`
- `tests/orchestration/prompts/test_environment_baseline.py`, one assertion; `tests/orchestration/session/test_session_topology_order.py`, one line
- `tests/orchestration/fixtures/records/session/ci_mode.record/` and `records/daily/ci_mode.record/`, and `fragment_source_failure.frames.json`, written again by their commands

### Edits

1. **`topologies/session/topology_definition.py`**, in the call to `Topology`, the line goes:

```python
        baseline=config.baseline or {},
```

2. **`tests/orchestration/prompts/test_environment_baseline.py`**. Old:

```python
    assert envs[0]["payload"]["baseline"] == baseline
    started = next(e["payload"] for e in envs if e["kind"] == "SessionStarted")
```

New:

```python
    started = next(e["payload"] for e in envs if e["kind"] == "SessionStarted")
```

3. **`tests/orchestration/fixtures/session_ci_topology.py`**, in its docstring. Old:

```
opens the first turn on `.run()`; (3) a `driver-stepper-on-returned` trigger that fires
the next turn's `UserMessage` on every turn end (`Returned`, or `Park` on an old record)
until the script exhausts. The
last entry in `turns` is `/exit`, which the existing `end-on-exit` trigger
```

New:

```
opens the first turn on `.run()`; (3) a `driver-stepper-on-returned` trigger that fires
the next turn's `UserMessage` on every `Returned` until the script exhausts. The
last entry in `turns` is `/exit`, which the existing `end-on-exit` trigger
```

The import goes:

```python
from topologies.session.events import Park
```

Old:

```python
        on=(Returned, Park),
```

New:

```python
        on=Returned,
```

In the call to `Topology`, these two lines go:

```python
        baseline=base.baseline,
        external=base.external + (Park,),
```

4. **`scripts/gen_parked_session_record.py`**. The import goes:

```python
from topologies.session.events import Park  # noqa: E402
```

The line of `on` and the two lines of the call change as in step 3; the three texts are the same.

5. **`tests/orchestration/session/test_session_topology_order.py`**, in `"ci"`. Old:

```python
            ("driver-stepper-on-returned", "driver_stepper", ["Park", "Returned"]),
```

New:

```python
            ("driver-stepper-on-returned", "driver_stepper", ["Returned"]),
```

6. The fixtures the CI session writes:

```
uv run --project . python scripts/gen_ci_records.py
SUBSTRATE_REGENERATE_FIXTURES=1 uv run --project . python -m pytest -q -p no:cacheprovider \
  tests/orchestration/prompts/test_fragment_source_failure.py::test_fragment_failure_frame_stream_is_pinned
```

### Content assertions

- `sh -c '! git grep -nE "baseline=base|\.external|external=|\bPark\b" -- tests/orchestration/fixtures/session_ci_topology.py scripts/gen_parked_session_record.py topologies/session/topology_definition.py'`
- The three fixtures differ from the committed ones in one thing, what the driver's Trigger listens to. This runs before the commit:

```
before=$(mktemp -d)
git archive HEAD tests/orchestration/fixtures | tar -x -C "$before"
uv run --project . python - "$before" <<'PY'
import json
import sys
from pathlib import Path

from substrate import all_divergences, read_record

FIXTURES = Path("tests/orchestration/fixtures")


def events_of(path):
    return list(read_record(path)) if path.is_dir() else json.loads(path.read_text())


for path in (
    FIXTURES / "records/session/ci_mode.record",
    FIXTURES / "records/daily/ci_mode.record",
    FIXTURES / "characterization/fragment_source_failure.frames.json",
):
    written = events_of(path)
    (started,) = [event for event in written if event["kind"] == "substrate.RunStarted"]
    (stepper,) = [
        trigger
        for trigger in started["payload"]["topology"]["triggers"]
        if trigger["id"] == "driver-stepper-on-returned"
    ]
    assert stepper["subscription"] == ["Returned"]
    stepper["subscription"] = ["Park", "Returned"]
    assert all_divergences(written, events_of(Path(sys.argv[1]) / path)) == [], path
PY
```

- `git diff --exit-code -- tests/orchestration/fixtures/parked_session.record`

### Command exit codes

- `uv run --project . ruff check topologies scripts tests/orchestration` returns 0
- `uv run --project . ruff format --check topologies scripts tests/orchestration` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/fixtures tests/orchestration/prompts tests/orchestration/records tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

`test_the_session_records_it_and_sends_it_on_the_system_channel` runs a session with a baseline: `SessionStarted` holds it and the model gets it. `test_parked_session_resumes.py` resumes the record of an earlier version under the changed topology.

## rules

- 11: a listener for an event nothing emits is code nobody uses.
- 16: the baseline has one home.

## done criteria

No topology of the app passes `baseline` or `external`.

## notes

One assertion goes (C12): it read `RunStarted.baseline`, the form this card moves the session off. The next one asks the same of `SessionStarted`.

`Park` is the end of a turn on old records. A Trigger answers only what its own run writes, and no Producer writes `Park`, so the driver never heard one. Views read it from an old record as before.

The committed records change by design (C9): a `RunStarted` says what each Trigger listens to.

`fragment_source_failure` is the one pinned frame stream whose session has the scripted driver. In all seven fixtures the `baseline` of `RunStarted` is already empty, so none changes for that field.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One line of the session and the two topologies built on it, one concept.

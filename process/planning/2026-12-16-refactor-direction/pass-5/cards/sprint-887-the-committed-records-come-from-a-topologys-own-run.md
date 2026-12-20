---
id: 887
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 887 — the committed records come from a topology's own run

*Committed in substrate-ui.*

## scope

`gen_ci_records.py` and `gen_parked_session_record.py` run their topologies with `Topology.run`, say what each function takes, and tell no history. The rule that starts the parked session's next turn is a Predicate. They write the records they wrote.

## prerequisites

- 446, 452, 453 (leave the session as used here), 851

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/generate/gen_ci_records.py`, `scripts/generate/gen_parked_session_record.py`, as card 851 leaves them
- `tests/orchestration/fixtures/session_ci_topology.py`, as card 446 leaves it
- `tests/orchestration/session/test_parked_session_resumes.py`
- `../substrate/src/substrate/topology/topology.py`, `run`
- `../substrate/docs/api.md`, "`Predicate`"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The committed records are not written again by this card: not the two CI records, and not `parked_session.record`, which stands for an earlier version.
- `parked_session_topology()` and `session_record_root(name)` keep their names.
- The body of the driver is recorded under the name it has, `_stepper_factory.<locals>.<lambda>`.

## artifact contract

### Files created

- none

### Files modified

- `scripts/generate/gen_ci_records.py`
- `scripts/generate/gen_parked_session_record.py`

### Edits

1. **`scripts/generate/gen_ci_records.py`**, the whole file below its two license lines. New:

```python
"""Write the committed CI-mode records of the session and daily topologies."""

from __future__ import annotations

import asyncio
import shutil
import sys
from pathlib import Path

from substrate_testing.calculator import CALCULATOR

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests" / "orchestration"))

from fixtures.session_ci_topology import ci_session_topology

RECORDS = Path(__file__).resolve().parents[2] / "tests" / "orchestration" / "fixtures" / "records"
CI_SESSION_RECORDS = ("session", "daily")


def session_record_root(name: str) -> Path:
    return RECORDS / name / "ci_mode.record"


async def write_record(root: Path) -> None:
    if root.exists():
        shutil.rmtree(root)
    root.parent.mkdir(parents=True, exist_ok=True)
    await ci_session_topology(tools=CALCULATOR).run(root)


async def generate() -> None:
    for name in CI_SESSION_RECORDS:
        await write_record(session_record_root(name))
    for lock in RECORDS.rglob(".lock"):
        lock.unlink()
    print(f"wrote CI-mode records for {len(CI_SESSION_RECORDS)} topologies under {RECORDS.parent}")


if __name__ == "__main__":
    asyncio.run(generate())
```

2. **`scripts/generate/gen_parked_session_record.py`**, the whole file below its two license lines. New:

```python
"""Write the committed record of a parked session: one turn replied, waiting for the next message.

The committed CI records all end with `SessionEnded`. This one does not: it drives one scripted turn
through a session and leaves the session's own policy in place, so the run pauses once the turn has
returned, and the record's events file keeps its `.open` suffix. It proves that a session parked by
earlier code resumes under later code.

So no test writes it, and it is not written again when the code changes. Run the script by hand, and
only to make the fixture anew under today's code:

    uv run --project . python scripts/generate/gen_parked_session_record.py
"""

from __future__ import annotations

import asyncio
import shutil
import sys
from collections.abc import AsyncIterator
from pathlib import Path

from substrate import Ctx, Initial, PerEvent, Predicate, Producer, Topology, Trigger, read_record
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_testing.calculator import CALCULATOR

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from topologies.session.configuration import SessionConfig
from topologies.session.events import Returned, SessionEnded, UserMessage
from topologies.session.session_vocabulary.kinds import SessionProducerKind, SessionTriggerId
from topologies.session.topology import SessionTopology

FIXTURES = Path(__file__).resolve().parents[2] / "tests" / "orchestration" / "fixtures"
PARKED_RECORD = FIXTURES / "parked_session.record"
TURNS = ("what is (2 + 3) times 4?",)

type Step = dict[str, int]


async def scripted_message(step: Step) -> AsyncIterator[UserMessage]:
    turn_index = step["turn_index"]
    if turn_index < len(TURNS):
        yield UserMessage(
            text=TURNS[turn_index],
            turn_index=turn_index,
            assembled_prompt="",
            slash_source="ci",
        )


scripted_message.__qualname__ = "_stepper_factory.<locals>.<lambda>"


has_more_turns: Predicate[Ctx[Returned]] = Predicate(
    lambda context: context.event.turn_index + 1 < len(TURNS)
)


def next_step(context: Ctx[Returned]) -> Step:
    return {"turn_index": context.event.turn_index + 1}


def parked_session_topology() -> Topology:
    session = SessionTopology(
        config=SessionConfig(
            driver=DeterministicResponder(seed=0),
            driver_name="deterministic",
            driver_context_tokens=4096,
            seed="you are a companion in a terminal session",
            tools=CALCULATOR,
            per_turn="",
            max_turns=200,
            turn_max_steps=8,
            session_id="s_PARKED",
            workspace_path="/tmp/session-parked",  # noqa: S108 — a label on the record, touches no files
            script=None,
        )
    )
    driver_stepper: Producer[Step, UserMessage] = Producer(
        scripted_message,
        (UserMessage,),
        name=SessionProducerKind.DRIVER_STEPPER,
        deterministic=True,
    )
    next_message: Trigger[Returned, Step] = Trigger(
        on=Returned,
        start=driver_stepper,
        when=has_more_turns,
        input=next_step,
        name=SessionTriggerId.DRIVER_STEPPER_ON_RETURNED,
        policy=PerEvent(),
    )
    return Topology(
        producers=(*session.producers, driver_stepper),
        views=session.views,
        triggers=(*session.triggers, next_message),
        routes=session.routes,
        initial=(*session.initial, Initial(driver_stepper, {"turn_index": 0})),
        termination=session.termination,
    )


async def write_parked_record() -> None:
    if PARKED_RECORD.exists():
        shutil.rmtree(PARKED_RECORD)
    result = await parked_session_topology().run(PARKED_RECORD)
    kinds = [event["kind"] for event in read_record(PARKED_RECORD)]
    of_the_session = [kind for kind in kinds if not kind.startswith("substrate.")]
    print(f"wrote {PARKED_RECORD} ({len(kinds)} frames)")
    print(f"run status: {result.status}")
    print(f"domain frames: {of_the_session}")
    if SessionEnded.__name__ in of_the_session:
        raise SystemExit("record is not parked: it holds a SessionEnded frame")


if __name__ == "__main__":
    asyncio.run(write_parked_record())
```

3. In the step above, `includes` is not named, because a session without a run session includes nothing. If `SessionTopology` includes a Topology when `config.run` is `None`, the builder stops.

4. The format:

```
uv run --project . ruff format scripts/generate/gen_ci_records.py scripts/generate/gen_parked_session_record.py
```

### Content assertions

- `sh -c '! grep -nE "[Ss]print|E402|Any\b|Runtime\(" scripts/generate/gen_ci_records.py scripts/generate/gen_parked_session_record.py'`
- The CI records written by the new script equal the committed ones event for event, and the records are put back:

```
bash -c '
set -eu
before=$(mktemp -d)
git archive HEAD tests/orchestration/fixtures/records | tar -x -C "$before"
trap "git checkout HEAD -- tests/orchestration/fixtures/records; git clean -fdq tests/orchestration/fixtures/records" EXIT
uv run --project . python scripts/generate/gen_ci_records.py
uv run --project . python - "$before" <<"PY"
import sys
from pathlib import Path

from substrate import all_divergences, read_record

for name in ("session", "daily"):
    path = Path("tests/orchestration/fixtures/records") / name / "ci_mode.record"
    assert all_divergences(list(read_record(path)), list(read_record(Path(sys.argv[1]) / path))) == [], name
PY
'
```

- The old parked topology and the new one leave the same record, each written to a scratch folder, and both are parked:

```
bash -c '
set -eu
git show HEAD:scripts/generate/gen_parked_session_record.py > scripts/generate/before.py
trap "rm -f scripts/generate/before.py" EXIT
PYTHONPATH=scripts/generate uv run --project . python - <<"PY"
import asyncio
import tempfile
from pathlib import Path

import before
import gen_parked_session_record as after
from substrate import Runtime, all_divergences, read_record


async def record_of(topology, root):
    result = await Runtime(root).run(topology)
    assert str(result.status) == "paused", result.status
    return list(read_record(root))


async def compare():
    with tempfile.TemporaryDirectory() as folder:
        old = await record_of(before.parked_session_topology(), Path(folder) / "old.record")
        new = await record_of(after.parked_session_topology(), Path(folder) / "new.record")
    assert all_divergences(new, old) == []
    assert not [event for event in new if event["kind"] == "SessionEnded"]


asyncio.run(compare())
PY
'
```

- `sh -c 'git diff --exit-code -- tests/orchestration/fixtures && test -z "$(git status --porcelain tests/orchestration/fixtures)"'`

### Command exit codes

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts/generate/gen_ci_records.py scripts/generate/gen_parked_session_record.py` returns 0
- `uv run --project . ruff check scripts/generate` returns 0
- `uv run --project . ruff format --check scripts/generate` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/generate/gen_ci_records.py scripts/generate/gen_parked_session_record.py` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_parked_session_resumes.py tests/orchestration/applications/test_golden_master.py -q -p no:cacheprovider` returns 0

## observation contract

`test_parked_session_resumes.py` resumes the committed record of an earlier version under `parked_session_topology()`.

## rules

- 8: the descriptions say what each record is for.
- 12: existing parts used: `Topology.run`, `Predicate`.
- 14: the old `_fresh` emptied a folder and gave it back; `write_record` does one job.
- 16: the input of the driver has a type, and the `hasattr` that allowed for another goes.

## done criteria

The two comparisons pass, and no fixture changes.

## notes

The name set on `scripted_message` is in the committed record, and a run says the body's name when it starts. The entry `__qualname__` of the dead-code baseline stays, for that line.

A bare function as a Trigger's `when` is deprecated (`docs/api.md`, "`Predicate`"). The Predicate changes nothing in this record. A rule's name reaches a record only through the id of a Trigger that has no name, and this one has: its id stays `driver-stepper-on-returned`. The third assertion compares the whole records.

A frame whose kind merely contained `SessionEnded` used to be refused too. The session has one such kind, `SessionEnded` itself.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

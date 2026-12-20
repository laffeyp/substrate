---
id: 988
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 988 — the CI session is put together in steps

*Committed in substrate-ui.*

## scope

`ci_session_topology` had 71 lines: it checked its script, built a session, and added a Producer and a Trigger. Each of the first and the last has a function of its own. The stepper's body says what it takes and gives, and the Trigger's `when` is a Predicate, where it was a bare function, a deprecated form.

## prerequisites

- 407, 408, 446, 452, 453 (change the module)
- 942 (its place)
- 961, 971, 972 (change its annotations and its description)

## context_files

- `../standards/python-form.md`, rules 14 and 16
- `../sdd-kit-3/AGENTS.md`
- `tests/fixtures/session_ci_topology.py`
- `scripts/generate/gen_ci_records.py`
- `../substrate/src/substrate/topology/topology.py`, where a body's qualified name and the description of a Trigger go on the record
- `../substrate/src/substrate/predicate/predicate.py`, `Predicate`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The two committed CI records match event for event.
- `ci_session_topology` keeps its name, its arguments and their defaults, and both refusals keep their texts.

## artifact contract

### Files created

- none

### Files modified

- `tests/fixtures/session_ci_topology.py`

### Edits

1. **`tests/fixtures/session_ci_topology.py`**. With its imports, new:

```python
from collections.abc import Callable, Mapping
```

Its line that imports from `substrate` takes `Predicate` too.

Everything below `_CI_TURNS_DEFAULT`, from `def _ci_stepper_factory` to the end of the file. New:

```python
StepperBody = Callable[[Mapping[str, int]], AsyncIterator[UserMessage]]


def _ci_stepper_factory(turns: tuple[str, ...]) -> StepperBody:
    async def _stepper(given: Mapping[str, int]) -> AsyncIterator[UserMessage]:
        turn_index = given["turn_index"]
        if turn_index < len(turns):
            yield UserMessage(
                text=turns[turn_index],
                turn_index=turn_index,
                assembled_prompt="",
                slash_source="ci",
            )

    _stepper.__qualname__ = "_ci_stepper_factory.<locals>.<lambda>"
    return _stepper


def _refuse_a_script_without_its_end(turns: tuple[str, ...]) -> None:
    if not turns:
        raise RegistrationError(
            "ci_session_topology: turns is empty; the last entry must be '/exit' so the CI "
            "record finalises via end-on-exit → SessionEnded."
        )
    if turns[-1] != "/exit":
        raise RegistrationError(
            f"ci_session_topology: turns[-1] must be '/exit' (got {turns[-1]!r}); "
            "the CI record needs a clean finalisation via end-on-exit → SessionEnded."
        )


def _next_turn(
    stepper: Producer[Mapping[str, int], UserMessage], turn_count: int
) -> Trigger[Returned, Mapping[str, int]]:
    return Trigger(
        on=Returned,
        start=stepper,
        when=Predicate(lambda context: context.event.turn_index + 1 < turn_count),
        input=lambda context: {"turn_index": context.event.turn_index + 1},
        name=SessionTriggerId.DRIVER_STEPPER_ON_RETURNED,
        policy=PerEvent(),
    )


def ci_session_topology(
    *,
    tools: dict[str, Tool],
    turns: tuple[str, ...] = _CI_TURNS_DEFAULT,
    session_id: str = _CI_SESSION_ID,
    per_turn: str = "",
    role: str | None = None,
    role_repo_root: Path | None = None,
    bundle: str | None = None,
    parent_context: dict[str, Any] | None = None,
) -> Topology:
    _refuse_a_script_without_its_end(turns)
    session = SessionTopology(
        SessionConfig(
            driver=DeterministicResponder(seed=0),
            driver_name="deterministic",
            driver_context_tokens=4096,
            seed=_CI_SEED,
            tools=tools,
            per_turn=per_turn,
            turn_max_steps=8,
            session_id=session_id,
            workspace_path=_CI_WORKSPACE,
            role=role,
            role_repo_root=role_repo_root,
            bundle=bundle,
            parent_context=parent_context,
            termination=threshold_count(SessionEnded.__name__, 1),
        )
    )
    stepper: Producer[Mapping[str, int], UserMessage] = Producer(
        _ci_stepper_factory(turns),
        (UserMessage,),
        name=SessionProducerKind.DRIVER_STEPPER,
        deterministic=True,
    )
    return Topology(
        producers=(*session.producers, stepper),
        views=session.views,
        triggers=(*session.triggers, _next_turn(stepper, len(turns))),
        routes=session.routes,
        initial=(*session.initial, Initial(stepper, {"turn_index": 0})),
        termination=session.termination,
    )
```

2. The imports left over and the format:

```
uv run --project . ruff check --select F401 --fix --quiet tests/fixtures/session_ci_topology.py
uv run --project . ruff format tests/fixtures/session_ci_topology.py
```

### Content assertions

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,F401,F811,F821 tests/fixtures` returns 0
- No function of the module has more than 50 lines:

```
uv run --project . python -c '
import ast
from pathlib import Path
tree = ast.parse(Path("tests/fixtures/session_ci_topology.py").read_text())
long = [node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.end_lineno - node.lineno >= 50]
assert long == [], long
'
```

- `grep -q '_stepper.__qualname__ = "_ci_stepper_factory.<locals>.<lambda>"' tests/fixtures/session_ci_topology.py`
- The Trigger asks a Predicate: `grep -q "when=Predicate(" tests/fixtures/session_ci_topology.py`
- The committed records do not change: `test -z "$(git status --porcelain -- tests/fixtures/records tests/fixtures/characterization)"`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/fixtures tests/topologies/session/test_golden_master.py tests/topologies/session/test_session_topology_order.py tests/topologies/session/prompt_assembly/test_fragment_source_failure.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_golden_master.py` runs the session again and compares it with both committed records.

## rules

- 14: the function names its steps: it refuses a bad script, builds the session, and adds the stepper and its Trigger.
- 16: the stepper is given a mapping with the turn's number, because `Initial` and the Trigger are the two that start it, and both give one.

## done criteria

Each function of the module does one step, and the two CI records are as they were.

## notes

The body asked whether its input had a `get`, and took turn 0 when it had not. Nothing starts it without a `turn_index`.

**What the committed records show of the Trigger.** `RunStarted` describes a Trigger by its id, the events it answers, its firing policy and the Producer it starts. It holds nothing of `when`. A Trigger with no `name` takes a word of its id from the name of its rule, but this one is named `driver-stepper-on-returned`, so its id is the same with a bare function and with a Predicate. The Predicate answers as the function did, so the same turns follow. Neither record changes.

`max_turns=200` and `script=None` are the defaults of `SessionConfig`, so the call names neither.

The line that sets `__qualname__` stays: a record holds the qualified name of each Producer's body, and both committed records hold this one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

---
id: 240
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 240 — substrate-ui's prompt and Producer tests read the Topology

## scope

In `../substrate-ui`, `tests/orchestration/prompts/test_seed_alone_exceeds.py` and `tests/orchestration/session/test_session_producers.py` read the initial Producers, the Producer kinds and the body of one Producer from the session's Topology. Neither names a `Registration`.

## prerequisites

- 066, 132 (give a Trigger its `kinds` and the Topology `bodies_for_run`)
- 249 (installs the substrate of this pass in that worktree)

## where this card runs

In `../substrate-ui`, on its branch `pass3-run2`, after card 239. `git status --short` prints nothing there before it begins. Every path and command below is from the root of `../substrate-ui`, unless it begins with `../`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/src/substrate/topology/topology.py`
- `tests/orchestration/prompts/test_seed_alone_exceeds.py`
- `tests/orchestration/session/test_session_producers.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/tests/orchestration/prompts/test_seed_alone_exceeds.py`
- `../substrate-ui/tests/orchestration/session/test_session_producers.py`

### Edits

**`../substrate-ui/tests/orchestration/prompts/test_seed_alone_exceeds.py`**, line 20. Old:

```python
from substrate import Initial, Producer, Runtime, Topology, read_record, Registration
```

New:

```python
from substrate import Initial, Producer, Runtime, Topology, read_record
```

**`../substrate-ui/tests/orchestration/prompts/test_seed_alone_exceeds.py`**, lines 35–84. Old:

```python
def _open(
    *,
    seed: str,
    driver_context_tokens: int,
    per_turn: str = "",
    session_id: str = "sess-1",
) -> Registration:
    return session_topology(
        config=session_config(
            driver=DeterministicResponder("x"),
            driver_context_tokens=driver_context_tokens,
            seed=seed,
            per_turn=per_turn,
            tools={},
            session_id=session_id,
            workspace_path="/tmp/x",
        )
    ).to_registration()


def test_small_seed_still_arms_the_initial() -> None:
    reg = _open(seed="you are a companion", driver_context_tokens=32768)
    kinds = {i.kind for i in reg.initials}
    assert SessionProducerKind.SESSION_PROMPT in kinds


def test_seed_exceeding_headroom_arms_the_initial() -> None:
    reg = _open(seed=varied_text(20000), driver_context_tokens=4096)
    kinds = {i.kind for i in reg.initials}
    assert SessionProducerKind.SESSION_PROMPT in kinds


def test_seed_plus_per_turn_crossing_boundary_arms_the_initial() -> None:
    reg = _open(seed=varied_text(12000), per_turn=varied_text(20000), driver_context_tokens=12288)
    kinds = {i.kind for i in reg.initials}
    assert SessionProducerKind.SESSION_PROMPT in kinds


@pytest.mark.asyncio
async def test_session_prompt_emits_exactly_one_warning_and_completes(tmp_path: Path) -> None:
    reg = _open(
        seed=varied_text(20000),
        driver_context_tokens=4096,
        session_id="sess-warn",
    )
    warning_reg = reg.producer_kinds[SessionProducerKind.SESSION_PROMPT]

    session_prompt: Producer[Any, Any] = Producer(
        warning_reg.factory(), (SessionWarning,), deterministic=True
    )
```

New:

```python
def _open(
    *,
    seed: str,
    driver_context_tokens: int,
    per_turn: str = "",
    session_id: str = "sess-1",
) -> Topology:
    return session_topology(
        config=session_config(
            driver=DeterministicResponder("x"),
            driver_context_tokens=driver_context_tokens,
            seed=seed,
            per_turn=per_turn,
            tools={},
            session_id=session_id,
            workspace_path="/tmp/x",
        )
    )


def _initial_kinds(topology: Topology) -> set[str]:
    return {initial.producer.kind for initial in topology.initial}


def test_small_seed_still_arms_the_initial() -> None:
    session = _open(seed="you are a companion", driver_context_tokens=32768)
    assert SessionProducerKind.SESSION_PROMPT in _initial_kinds(session)


def test_seed_exceeding_headroom_arms_the_initial() -> None:
    session = _open(seed=varied_text(20000), driver_context_tokens=4096)
    assert SessionProducerKind.SESSION_PROMPT in _initial_kinds(session)


def test_seed_plus_per_turn_crossing_boundary_arms_the_initial() -> None:
    session = _open(
        seed=varied_text(12000), per_turn=varied_text(20000), driver_context_tokens=12288
    )
    assert SessionProducerKind.SESSION_PROMPT in _initial_kinds(session)


@pytest.mark.asyncio
async def test_session_prompt_emits_exactly_one_warning_and_completes(tmp_path: Path) -> None:
    session = _open(
        seed=varied_text(20000),
        driver_context_tokens=4096,
        session_id="sess-warn",
    )
    warning_body = session.bodies_for_run()[SessionProducerKind.SESSION_PROMPT]

    session_prompt: Producer[Any, Any] = Producer(
        warning_body, (SessionWarning,), deterministic=True
    )
```

**`../substrate-ui/tests/orchestration/session/test_session_producers.py`**, lines 52–53. Old:

```python
    reg = _topo(tmp_path).to_registration()
    assert set(reg.producer_kinds) == {
```

New:

```python
    session = _topo(tmp_path)
    assert {producer.kind for producer in session.producers} == {
```

**`../substrate-ui/tests/orchestration/session/test_session_producers.py`**, lines 64–66. Old:

```python
    on_lifecycle = [
        t.id for t in reg.triggers if PRODUCER_COMPLETED in (t.subscription.kinds or frozenset())
    ]
```

New:

```python
    on_lifecycle = [
        trigger.id for trigger in session.triggers if PRODUCER_COMPLETED in trigger.kinds
    ]
```

**`../substrate-ui/tests/orchestration/session/test_session_producers.py`**, lines 134–136. Old:

```python
    reg = topo.to_registration()
    assert SessionProducerKind.SESSION_PROMPT in reg.producer_kinds
    assert [i.kind for i in reg.initials] == [SessionProducerKind.SESSION_PROMPT]
```

New:

```python
    assert SessionProducerKind.SESSION_PROMPT in {producer.kind for producer in topo.producers}
    assert [initial.producer.kind for initial in topo.initial] == [
        SessionProducerKind.SESSION_PROMPT
    ]
```

### Content assertions

- `sh -c '! grep -niE "to_registration|\bRegistration\b" tests/orchestration/prompts/test_seed_alone_exceeds.py tests/orchestration/session/test_session_producers.py'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/prompts/test_seed_alone_exceeds.py tests/orchestration/session/test_session_producers.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/prompts/test_seed_alone_exceeds.py tests/orchestration/session/test_session_producers.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/prompts/test_seed_alone_exceeds.py tests/orchestration/session/test_session_producers.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add tests/orchestration/prompts/test_seed_alone_exceeds.py tests/orchestration/session/test_session_producers.py
git commit -m "pass 3, card 240: the prompt and Producer tests read the Topology"
```

## observation contract

None; the card changes no behavior.

## rules

- 12: three tests asked for the initial kinds in the same words; one function asks now.
- 21: the tests read the Topology that the session gives its caller.

## done criteria

Both files pass and name no `Registration`.

## notes

A Producer's `kind` is a plain string and `SessionProducerKind` is a `StrEnum`, so the two compare and hash alike, as before.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

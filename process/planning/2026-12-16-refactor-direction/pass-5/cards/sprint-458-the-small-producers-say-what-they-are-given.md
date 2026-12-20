---
id: 458
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 458 — the small Producers say what they are given

*Committed in substrate-ui.*

## scope

The bodies of `return`, `session_end`, `session_started` and `first_message` in `producers/lifecycle.py` name the type of their input and of what they give. Each reads the fields its Triggers always set. The module breaks no code of the standard.

## prerequisites

- 388 (leaves the `lifecycle.py` this card quotes)
- 407, 452 (change its imports)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/producers/lifecycle.py`, as cards 388, 407 and 452 leave it
- `topologies/session/producers/registrations.py`, the calls of the four
- `topologies/session/triggers/factories.py`, the `input` of each Trigger that starts one

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each body keeps its name and its place in its function, because the record holds both.
- The events are those of today.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/producers/lifecycle.py`

### Edits

**`topologies/session/producers/lifecycle.py`**. Below the imports. Old:

```python
if TYPE_CHECKING:
    from topologies.session.configuration import SessionConfig


def return_factory() -> Callable[[], Any]:
    async def _return(inp: Any) -> AsyncIterator[Returned]:
        yield Returned(
            turn_index=int(inp.get("turn_index", 0)),
            reason=str(inp.get("reason", ReturnReason.REPLIED)),
            detail=str(inp.get("detail", "")),
        )

    return lambda: _return


def session_end_factory() -> Callable[[], Any]:
    async def _session_end(inp: Any) -> AsyncIterator[SessionEnded]:
        reason = (
            str(inp.get("reason", SessionEndReason.USER_EXIT))
            if hasattr(inp, "get")
            else str(SessionEndReason.USER_EXIT)
        )
        total_turns = int(inp.get("total_turns", 0)) if hasattr(inp, "get") else 0
        yield SessionEnded(reason=reason, total_turns=total_turns)

    return lambda: _session_end


def session_started_factory(config: SessionConfig) -> Callable[[], Any]:
```

New:

```python
if TYPE_CHECKING:
    from topologies.session.configuration import SessionConfig

type Given = Mapping[str, Any]


def return_factory() -> Callable[[], Callable[[Given], AsyncIterator[Returned]]]:
    async def _return(given: Given) -> AsyncIterator[Returned]:
        yield Returned(
            turn_index=int(given["turn_index"]),
            reason=str(given["reason"]),
            detail=str(given.get("detail", "")),
        )

    return lambda: _return


def session_end_factory() -> Callable[[], Callable[[Given], AsyncIterator[SessionEnded]]]:
    async def _session_end(given: Given) -> AsyncIterator[SessionEnded]:
        yield SessionEnded(reason=str(given["reason"]), total_turns=int(given["total_turns"]))

    return lambda: _session_end


def session_started_factory(
    config: SessionConfig,
) -> Callable[[], Callable[[Given], AsyncIterator[SessionStarted]]]:
```

Old:

```python
    async def _session_started(_inp: Any) -> AsyncIterator[SessionStarted]:
```

New:

```python
    async def _session_started(_given: Given) -> AsyncIterator[SessionStarted]:
```

Old:

```python
def first_message_factory(user_message: UserMessage) -> Callable[[], Any]:
    async def _first_message(_inp: Any) -> AsyncIterator[UserMessage]:
```

New:

```python
def first_message_factory(
    user_message: UserMessage,
) -> Callable[[], Callable[[Given], AsyncIterator[UserMessage]]]:
    async def _first_message(_given: Given) -> AsyncIterator[UserMessage]:
```

The two imports whose defaults are gone go:

```python
from topologies.session.session_vocabulary.kinds import ReturnReason
from topologies.session.session_vocabulary.kinds import SessionEndReason
```

### Content assertions

- `sh -c '! grep -nE "\binp\b|hasattr" topologies/session/producers/lifecycle.py'`
- `git diff --exit-code -- tests/orchestration/fixtures`

### Command exit codes

- `uv run --project . ruff check topologies/session/producers/lifecycle.py` returns 0
- `uv run --project . ruff format --check topologies/session/producers/lifecycle.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,F401,D100,D400 topologies/session/producers/lifecycle.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/producers/lifecycle.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The pinned records hold a `Returned` and a `SessionEnded` of each kind.

## rules

- 16: the input is what a Trigger of the session builds; the body reads it and checks nothing a second time.

## done criteria

Ruff finds nothing in `lifecycle.py`.

## notes

The Triggers that start `return` set `turn_index` and `reason`, and the one for a model's error `detail` too. The three that start `session_end` set `reason` and `total_turns`. No test and no script calls a body by itself.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

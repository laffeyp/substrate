---
id: 338
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 338 — the session's projections name their kinds and producers

## scope

In `../substrate-ui`, the five projection classes of `topologies/session/views/projections.py` state `kinds` and `producers` and hold no `Subscription`. `test_defect_turn_state_view.py` reads `kinds` from the projection.

## prerequisites

- 331, 332 (substrate reads `kinds` and `producers` from a projection)
- 333 to 337, and 347 (every substrate card before substrate-ui's)

## where this card runs

In `../substrate-ui`, on its branch `pass3-run2`, as the first card of this deck built there. From the root of the substrate worktree:

```sh
cd ../substrate-ui
git branch --show-current
git status --short
test -d node_modules || npm ci
bash scripts/install-local-substrate.sh
```

The second command prints `pass3-run2` and the third prints nothing; otherwise stop. The last installs the substrate of `../substrate` as it stands: substrate-ui runs on an installed copy, and the copy from before card 331 cannot read a projection that has no `subscription`. The commit hook needs `node_modules`. Every path and command below is from the root of `../substrate-ui`, unless it begins with `../`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/views/projections.py`
- `tests/orchestration/session/test_defect_turn_state_view.py`
- `../substrate/src/substrate/view/view.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each View listens to the same kinds, folds the same way and keeps its wire name.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/topologies/session/views/projections.py`
- `../substrate-ui/tests/orchestration/session/test_defect_turn_state_view.py`

### Edits

**`topologies/session/views/projections.py`**, lines 24–27. Old:

```python
    KindBuffer,
    KindCount,
    Subscription,
    View,
```

New:

```python
    KindBuffer,
    KindCount,
    View,
```

**`topologies/session/views/projections.py`**, lines 66–71. Old:

```python
class LiveUserTurns:
    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(kinds=frozenset({UserMessage.__name__}))
        self._n = 0
```

New:

```python
class LiveUserTurns:
    deterministic = True
    kinds = frozenset({UserMessage.__name__})
    producers: frozenset[str] = frozenset()

    def __init__(self) -> None:
        self._n = 0
```

**`topologies/session/views/projections.py`**, lines 83–88. Old:

```python
class TurnHistory:
    deterministic = True

    def __init__(self, kinds: frozenset[str]) -> None:
        self.subscription = Subscription(kinds=kinds | {PromptComposed.__name__})
        self._turns: list[list[Any]] = []
```

New:

```python
class TurnHistory:
    deterministic = True
    producers: frozenset[str] = frozenset()

    def __init__(self, kinds: frozenset[str]) -> None:
        self.kinds = kinds | {PromptComposed.__name__}
        self._turns: list[list[Any]] = []
```

**`topologies/session/views/projections.py`**, lines 147–154. Old:

```python
class FragmentCohort:
    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(
            kinds=frozenset({PromptFragment.__name__, PromptComposed.__name__})
        )
        self._session_open: list[tuple[int, dict[str, Any]]] = []
```

New:

```python
class FragmentCohort:
    deterministic = True
    kinds = frozenset({PromptFragment.__name__, PromptComposed.__name__})
    producers: frozenset[str] = frozenset()

    def __init__(self) -> None:
        self._session_open: list[tuple[int, dict[str, Any]]] = []
```

**`topologies/session/views/projections.py`**, lines 200–209. Old:

```python
class SessionSettings:
    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(
            kinds=frozenset(
                {SessionStarted.__name__, PromptFragment.__name__, SessionChanged.__name__}
            )
        )
        self._settings: dict[str, str] = {}
```

New:

```python
class SessionSettings:
    deterministic = True
    kinds = frozenset({SessionStarted.__name__, PromptFragment.__name__, SessionChanged.__name__})
    producers: frozenset[str] = frozenset()

    def __init__(self) -> None:
        self._settings: dict[str, str] = {}
```

**`topologies/session/views/projections.py`**, lines 232–251. Old:

```python
class TurnStateView:
    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(
            kinds=frozenset(
                {
                    RUN_STARTED,
                    UserMessage.__name__,
                    PRODUCER_STARTED,
                    PRODUCER_COMPLETED,
                    PRODUCER_FAILED,
                    ModelReply.__name__,
                    ToolResult.__name__,
                    Returned.__name__,
                    SessionEnded.__name__,
                }
            )
        )
        self._state = INITIAL_TURN_STATE
```

New:

```python
class TurnStateView:
    deterministic = True
    kinds = frozenset(
        {
            RUN_STARTED,
            UserMessage.__name__,
            PRODUCER_STARTED,
            PRODUCER_COMPLETED,
            PRODUCER_FAILED,
            ModelReply.__name__,
            ToolResult.__name__,
            Returned.__name__,
            SessionEnded.__name__,
        }
    )
    producers: frozenset[str] = frozenset()

    def __init__(self) -> None:
        self._state = INITIAL_TURN_STATE
```

**`tests/orchestration/session/test_defect_turn_state_view.py`**, line 51. Old:

```python
        if event.kind in view.subscription.kinds:
```

New:

```python
        if event.kind in view.kinds:
```

### Content assertions

- `sh -c '! grep -niw subscription topologies/session/views/projections.py tests/orchestration/session/test_defect_turn_state_view.py'`
- `sh -c 'test "$(grep -c "producers: frozenset\[str\] = frozenset()" topologies/session/views/projections.py)" = 5'`

### Command exit codes

- `uv run --project . ruff check topologies/session/views/projections.py tests/orchestration/session/test_defect_turn_state_view.py` returns 0
- `uv run --project . ruff format --check topologies/session/views/projections.py tests/orchestration/session/test_defect_turn_state_view.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_defect_turn_state_view.py tests/orchestration/session/test_session_topology_order.py tests/orchestration/session/test_scripted_session_declaration.py tests/orchestration/session/test_session_turn_numbering.py tests/orchestration/session/test_interrupt_end_to_end.py tests/orchestration/session/test_parked_session_record_sources_agree.py tests/orchestration/drivers/test_context_window.py tests/orchestration/prompts/test_harness_prompt_measured.py tests/orchestration/prompts/test_turn_counted_once.py tests/orchestration/prompts/test_session_open_fragments.py tests/orchestration/bundles/test_bundle_style_stack.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add topologies/session/views/projections.py tests/orchestration/session/test_defect_turn_state_view.py
git commit -m "pass 3, card 338: the session's projections name their kinds and producers"
```

## observation contract

`test_interrupt_end_to_end.py` and `test_session_turn_numbering.py` run sessions, whose Views are these.

## rules

- 15: what does not change from one object to the next is on the class, and `__init__` sets the state.
- 16: each projection states once what it listens to.

## done criteria

The session runs on projections that name no `Subscription`.

## notes

The eight Views keep the old form, `View(name, make, decode)`. The plan moves the session onto the new forms in pass 5, and five test files fold these classes directly. `TurnHistory` takes its kinds as an argument, so it alone sets `kinds` in `__init__`.

The dead-code check does not ask for `kinds` or `producers` in `vulture_whitelist.py`: run on a small class with both attributes beside the scanned files, vulture reports neither.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the tests that run a session.
- [x] Two files, one concept.

---
id: 577
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 577 — a turn takes its own events

*Committed in substrate-ui.*

## scope

In `topologies/session/session_records/session_record.py` a turn being read takes each event of it in one method, and `SessionRecord.turns`, of complexity 12, only says which turn an event belongs to. `SessionRecord.of` makes itself from a `Record` through the events that record gives, and not through its private list.

## prerequisites

- 384 (leaves the imports of the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_records/session_record.py`, as card 384 leaves it
- `../substrate/src/substrate/record/read_model.py`, `Record`
- `tests/orchestration/session/test_session_record_turns.py`, `test_record_shapes_both_read.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A reply, an answer or a thought before any message opens a turn with no message, of index 0.
- The final reply of a turn is the last one `is_final_reply` accepts; a `FinalAnswer` of an old record is one.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_records/session_record.py`
- `scripts/complexity_baseline.json`, one entry goes

### Edits

1. `_TurnBuilder`, the whole class. New:

```python
_EVENTS_OF_A_TURN = (ModelReply.__name__, FinalAnswer.__name__, ModelThinking.__name__)


class _TurnBuilder:
    def __init__(self, index: int, user_text: str) -> None:
        self._index = index
        self._user_text = user_text
        self._replies: list[tuple[int, str, str | None]] = []
        self._thinking: list[str] = []
        self._final_seq: int | None = None
        self._final_text = ""

    def take(self, kind: str, seq: int, payload: Mapping[str, Any]) -> None:
        if kind == ModelThinking.__name__:
            self._thinking.append(str(payload.get("chunk", "")))
            return
        text = str(payload.get("text", ""))
        if kind == ModelReply.__name__:
            self._replies.append((seq, text, payload.get("stop_reason")))
        if is_final_reply(kind, payload):
            self._final_seq, self._final_text = seq, text

    def build(self) -> Turn:
        return Turn(
            index=self._index,
            user_text=self._user_text,
            replies=tuple(self._replies),
            thinking=tuple(self._thinking),
            final_reply_seq=self._final_seq,
            final_reply_text=self._final_text,
        )
```

2. In `SessionRecord.of`. Old:

```python
            return cls(source.root, source._frames)
```

New:

```python
            return cls(source.root, list(source.events_raw()))
```

3. `turns`, the whole method. New:

```python
    def turns(self) -> list[Turn]:
        builders: list[_TurnBuilder] = []
        for envelope in self._envelopes():
            kind = str(envelope.get("kind"))
            held = envelope.get("payload")
            payload: Mapping[str, Any] = held if isinstance(held, Mapping) else {}
            if kind == UserMessage.__name__:
                index = int(payload.get("turn_index", len(builders)))
                builders.append(_TurnBuilder(index, str(payload.get("text", ""))))
            elif kind in _EVENTS_OF_A_TURN:
                if not builders:
                    builders.append(_TurnBuilder(0, ""))
                builders[-1].take(kind, int(envelope.get("seq", -1)), payload)
        return [builder.build() for builder in builders]
```

4. `uv run --project . python scripts/check_complexity.py --prune`. The entry of `SessionRecord.turns` goes, and no other.

### Content assertions

- `sh -c '! grep -nE "_frames|__slots__|_open_implicit" topologies/session/session_records/session_record.py'`
- `sh -c '! grep -n "session_records/session_record.py" scripts/complexity_baseline.json'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_records/session_record.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_records/session_record.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/session_records/session_record.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_records/session_record.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_session_record_turns.py tests/orchestration/session/test_record_shapes_both_read.py tests/orchestration/session/test_harness_tool_calls.py tests/orchestration/language tests/orchestration/session_runs/test_run_session.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_session_record_turns.py` reads the turns of every committed record of a session, and `test_record_shapes_both_read.py` those of the old and the new shape.

## rules

- 12: `events_raw` is the public way to a record's frames.
- 14: the record finds the turn, and the turn takes the event.
- 15: a turn being read keeps its own state, and nobody sets it from outside.

## done criteria

Nothing in the app reads a private attribute of `Record`.

## notes

The turn an event belongs to is always the last one opened, which is why one list is enough.

`Turn.pairings` is called by a test alone and keeps its entry in the dead-code baseline.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its baseline, one concept.

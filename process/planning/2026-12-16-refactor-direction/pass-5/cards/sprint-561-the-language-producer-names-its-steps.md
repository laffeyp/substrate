---
id: 561
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 561 — the language Producer names its steps

*Committed in substrate-ui.*

## scope

The body of the `language` Producer in `topologies/session/language_analysis/producer.py` reads the turn and calls two functions: one gives the profiles of its texts, the other the alarms of the watched measures. Its input and what it yields have types. The events it records are those of today.

## prerequisites

- 554 (leaves the imports this card quotes)
- 558 (leaves `detect`)
- 443 (the last card that writes the pinned frames of the Producer before this one)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/language_analysis/producer.py`
- `topologies/session/events.py`, `LanguageProfile` and `LanguageDrift`
- `topologies/session/producers/registrations.py`, the call of the factory
- `tests/orchestration/language/test_language_producer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The body keeps its name, `language_producer_factory.<locals>._language`: a `RunStarted` holds it.
- The profiles come before the alarms, the user's before the replies, the replies before the relation.
- `producer.profile` stays a name of the module; a test replaces it to make the Producer fail.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/producer.py`
- `scripts/complexity_baseline.json`, one entry goes
- `scripts/baselines/names.json`, one line goes if the file holds no abbreviation

### Edits

1. **`producer.py`**, the whole file below its two license lines. New:

```python
"""The `language` Producer: the profiles of a turn's texts, and an alarm when a measure drifts."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

import msgspec

from substrate import read_range
from topologies.session.events import LanguageDrift
from topologies.session.events import LanguageProfile
from topologies.session.events import ModelReply
from topologies.session.events import UserMessage
from topologies.session.language_analysis.lines import relation_values
from topologies.session.language_analysis.settings import WATCHED
from topologies.session.language_analysis.text_measurement import PREPROCESSING
from topologies.session.language_analysis.text_measurement.drift import DEFAULT_DRIFT
from topologies.session.language_analysis.text_measurement.drift import detect
from topologies.session.language_analysis.text_measurement.profile import profile
from topologies.session.session_records.session_record import turn_pairings
from topologies.session.session_vocabulary.kinds import DELEGATE_SLASH_SOURCE
from topologies.session.session_vocabulary.kinds import LanguagePairing
from topologies.session.session_vocabulary.kinds import LanguageStream

_TURN_INDEX = "turn_index"
_FROM_SEQ = "from_seq"
_TO_SEQ = "to_seq"

type LanguageBody = Callable[[Mapping[str, int]], AsyncIterator[LanguageProfile | LanguageDrift]]


class _TurnTexts:
    def __init__(self, turn: int, events: Sequence[Mapping[str, Any]]) -> None:
        self.turn = turn
        self.message_seq, self.message = _recorded(events, UserMessage)[0]
        self.replies = _recorded(events, ModelReply)


def _recorded[Recorded](
    events: Sequence[Mapping[str, Any]], event_type: type[Recorded]
) -> list[tuple[int, Recorded]]:
    return [
        (int(event["seq"]), msgspec.convert(event["payload"], event_type))
        for event in events
        if event["kind"] == event_type.__name__
    ]


def language_input(turn_index: int, from_seq: int, to_seq: int) -> dict[str, int]:
    return {_TURN_INDEX: turn_index, _FROM_SEQ: from_seq, _TO_SEQ: to_seq}


def language_producer_factory(own_record: Callable[[], Path]) -> Callable[[], LanguageBody]:
    async def _language(
        given: Mapping[str, int],
    ) -> AsyncIterator[LanguageProfile | LanguageDrift]:
        root, first = own_record(), given[_FROM_SEQ]
        events = list(read_range(root, first, given[_TO_SEQ], resolve_blobs=True))
        profiles = list(_profiles(_TurnTexts(given[_TURN_INDEX], events)))
        for measured in profiles:
            yield measured
        before = list(read_range(root, 0, first - 1))
        earlier = [measured for _, measured in _recorded(before, LanguageProfile)]
        for drift in _drifts(earlier, profiles):
            yield drift

    return lambda: _language


def _profiles(texts: _TurnTexts) -> Iterator[LanguageProfile]:
    delegated = texts.message.slash_source == DELEGATE_SLASH_SOURCE
    user = LanguageStream.DELEGATE if delegated else LanguageStream.USER
    measured = _text_profile(texts.turn, user, texts.message_seq, texts.message.text)
    yield measured
    for seq, reply in texts.replies:
        yield _text_profile(texts.turn, LanguageStream.MODEL, seq, reply.text, reply.step)
    replies = [(reply.text, reply.stop_reason) for _, reply in texts.replies]
    for pairing, reply_text in turn_pairings(replies):
        yield LanguageProfile(
            stream=LanguageStream.RELATION,
            turn_index=texts.turn,
            source_seq=texts.replies[-1][0],
            step=None,
            pairing=pairing,
            library=measured.library,
            preprocessing=PREPROCESSING,
            instrument_sha256=measured.instrument_sha256,
            measures=relation_values(texts.message.text, reply_text),
        )


def _text_profile(
    turn: int, stream: LanguageStream, seq: int, text: str, step: int | None = None
) -> LanguageProfile:
    measured = profile(text)
    return LanguageProfile(
        stream=stream,
        turn_index=turn,
        source_seq=seq,
        step=step,
        pairing=None,
        library=measured.library,
        preprocessing=PREPROCESSING,
        instrument_sha256=measured.instrument_sha256,
        measures=measured.measures,
    )


def _drifts(
    earlier: list[LanguageProfile], profiles: list[LanguageProfile]
) -> Iterator[LanguageDrift]:
    for stream in (LanguageStream.MODEL, LanguageStream.USER):
        of_the_turn = [measured for measured in profiles if measured.stream is stream]
        if not of_the_turn:
            continue
        series = [*_series(earlier, stream), of_the_turn[-1]]
        for measure in WATCHED:
            drift = _drift_at_the_end(series, measure)
            if drift is not None:
                yield drift


def _series(earlier: list[LanguageProfile], stream: LanguageStream) -> list[LanguageProfile]:
    if stream is not LanguageStream.MODEL:
        return [measured for measured in earlier if measured.stream is stream]
    finals = {
        measured.source_seq
        for measured in earlier
        if measured.stream is LanguageStream.RELATION
        and measured.pairing is LanguagePairing.FINAL
    }
    return [
        measured
        for measured in earlier
        if measured.stream is stream and measured.source_seq in finals
    ]


def _drift_at_the_end(series: list[LanguageProfile], measure: str) -> LanguageDrift | None:
    newest = series[-1]
    if newest.measures.get(measure) is None:
        return None
    values = [
        float(value)
        for measured in series
        if (value := measured.measures.get(measure)) is not None
    ]
    alarms = detect(values, DEFAULT_DRIFT)
    if not alarms or alarms[-1].index != len(values) - 1:
        return None
    return LanguageDrift(
        stream=newest.stream,
        measure=measure,
        direction=alarms[-1].direction,
        statistic=alarms[-1].statistic,
        source_seq=newest.source_seq,
        series_length=len(values),
        delta=DEFAULT_DRIFT.delta,
        threshold=DEFAULT_DRIFT.threshold,
        warmup=DEFAULT_DRIFT.warmup,
    )


__all__ = ["language_input", "language_producer_factory"]
```

2. `uv run --project . ruff format topologies/session/language_analysis/producer.py`, then `uv run --project . python scripts/check_complexity.py --prune`. The entry of `language_producer_factory` goes, and no other.

3. **`scripts/baselines/names.json`**. The line goes:

```json
  "substrate-ui/topologies/session/language_analysis/producer.py": 1,
```

### Content assertions

- `git diff --exit-code HEAD -- tests/orchestration/fixtures`
- `sh -c '! grep -n "language_analysis/producer.py" scripts/complexity_baseline.json scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check topologies/session/language_analysis/producer.py` returns 0
- `uv run --project . ruff format --check topologies/session/language_analysis/producer.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/language_analysis/producer.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/producer.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/language tests/orchestration/session/test_session_declared.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_language_frame_stream_is_pinned` compares every event of two turns, and `test_a_jump_in_reply_length_is_a_drift` reads an alarm.

## rules

- 14: the body reads, and two functions decide.
- 16: the input is a mapping of three numbers, and the body says which events it gives.
- 18: the profiles and the alarms are worked out from values; only the body opens the record.

## done criteria

No `Any` stands in a signature of the body, and the pinned frames do not change.

## notes

`profiles` is made whole before the first is yielded, as today, so a measure that fails leaves no half of a turn on the record.

A turn's replies are never empty: the Trigger that starts the Producer answers a final reply.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its baselines, one concept.

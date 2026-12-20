---
id: 560
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 560 — the lines of a record come from a reader

*Committed in substrate-ui.*

## scope

`language_lines` in `topologies/session/language_analysis/lines.py`, one function of complexity 16 that kept six variables and two inner functions, becomes `_LineReader`, with one method for each kind of event. The module stops passing on two names of `session_vocabulary.kinds`; their one reader, a test, takes them from there. Every line is the one of today.

## prerequisites

- 554 (leaves the imports this card quotes)
- 555 (pins the lines of a list of events)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/language_analysis/lines.py`
- `topologies/session/session_records/session_record.py`, `turn_pairings`
- `tests/orchestration/language/test_language_lines.py`, `test_language_lines_record_order.py`, `test_defect_final_reply_rule.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A turn's relation lines come when the next message comes, or at the end, and are read against the windows as they then stand, before that message joins its own.
- A reply is paired with the latest message before it, whatever turn number either carries.
- `language_lines` takes a record's folder or its events, and gives the lines one by one.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/lines.py`
- `tests/orchestration/language/test_language_lines.py`, two imports
- `scripts/complexity_baseline.json`, one entry goes

### Edits

1. **`lines.py`**, the whole file below its two license lines. New:

```python
"""Language lines: every text of a session record, measured, as canonical JSON."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path
from typing import Any

from substrate import RUN_STARTED, read_record
from topologies.session.events import ModelReply
from topologies.session.events import PromptComposed
from topologies.session.events import SessionChanged
from topologies.session.events import SessionStarted
from topologies.session.events import UserMessage
from topologies.session.language_analysis.text_measurement import parse
from topologies.session.language_analysis.text_measurement import relation
from topologies.session.language_analysis.text_measurement import words
from topologies.session.language_analysis.text_measurement.measures import MIN_WORDS_ENTROPY
from topologies.session.language_analysis.text_measurement.measures import MIN_WORDS_LSM
from topologies.session.language_analysis.text_measurement.profile import profile
from topologies.session.session_records.session_record import turn_pairings
from topologies.session.session_vocabulary.controls import SESSION_CHANGE_FIELDS
from topologies.session.session_vocabulary.kinds import DELEGATE_SLASH_SOURCE
from topologies.session.session_vocabulary.kinds import LanguageStream

WINDOW_WORDS = MIN_WORDS_ENTROPY

type RecordedEvent = Mapping[str, Any]
type Line = dict[str, Any]


class _Window:
    def __init__(self) -> None:
        self._texts: list[tuple[str, int]] = []

    def add(self, text: str) -> None:
        self._texts.append((text, len(words(parse(text)))))
        total = 0
        for at in range(len(self._texts) - 1, -1, -1):
            total += self._texts[at][1]
            if total >= WINDOW_WORDS:
                self._texts = self._texts[at:]
                return

    def joined(self) -> str:
        return "\n\n".join(text for text, _ in self._texts)

    def measures(self) -> dict[str, Any]:
        return {
            **profile(self.joined()).measures,
            "window_words": sum(count for _, count in self._texts),
            "window_texts": len(self._texts),
        }


class _Turn:
    def __init__(self, index: int, message: str) -> None:
        self.index = index
        self.message = message
        self.replies: list[tuple[str, str | None]] = []


class _LineReader:
    def __init__(self) -> None:
        self._keys: dict[str, Any] = {}
        self._settings: dict[str, Any] = {}
        self._guidance: str | None = None
        self._user_window = _Window()
        self._model_window = _Window()
        self._turn: _Turn | None = None
        self._relation_head: Line | None = None
        self._changes = {
            RUN_STARTED: self._take_run,
            SessionStarted.__name__: self._take_session,
            SessionChanged.__name__: self._take_setting,
        }
        self._measured = {
            PromptComposed.__name__: self._prompt_line,
            UserMessage.__name__: self._message_line,
            ModelReply.__name__: self._reply_line,
        }

    def read(self, event: RecordedEvent) -> Iterator[Line]:
        kind = event["kind"]
        if kind == UserMessage.__name__:
            yield from self.relation_lines()
        if kind in self._changes:
            self._changes[kind](event["payload"])
        elif kind in self._measured:
            yield self._measured[kind](event)

    def relation_lines(self) -> Iterator[Line]:
        turn, head = self._turn, self._relation_head
        if turn is None or head is None:
            return
        self._relation_head = None
        window_style = relation.lsm(
            parse(self._user_window.joined()), parse(self._model_window.joined()), MIN_WORDS_LSM
        )
        for pairing, reply in turn_pairings(turn.replies):
            yield {
                **head,
                **profile("").provenance(),
                "turn": turn.index,
                "pairing": str(pairing),
                "values": {
                    **relation_values(turn.message, reply),
                    **{f"window_{name}": value for name, value in window_style.items()},
                },
            }

    def _take_run(self, payload: Mapping[str, Any]) -> None:
        self._keys["topology"] = payload.get("name")

    def _take_session(self, payload: Mapping[str, Any]) -> None:
        self._keys.update(
            session_id=payload["session_id"],
            driver_model=payload["driver_model"],
            model_class=payload.get("model_class", ""),
            workspace_shape=payload["workspace_shape"],
        )
        self._settings.update(
            {field: payload[field] for field in SESSION_CHANGE_FIELDS if field in payload}
        )
        self._settings["driver"] = payload["driver_model"]

    def _take_setting(self, payload: Mapping[str, Any]) -> None:
        if payload["field"] in SESSION_CHANGE_FIELDS:
            self._settings[payload["field"]] = payload["new"]

    def _prompt_line(self, event: RecordedEvent) -> Line:
        payload = event["payload"]
        system = payload.get("system", "")
        self._guidance = hashlib.sha256(system.encode("utf-8")).hexdigest()
        text = profile(payload["text"])
        return {
            **self._head(event, LanguageStream.COMPOSED),
            **text.provenance(),
            "values": {"text": text.measures, "system": profile(system).measures},
        }

    def _message_line(self, event: RecordedEvent) -> Line:
        payload = event["payload"]
        self._turn = _Turn(payload["turn_index"], payload["text"])
        source = payload.get("slash_source")
        if source == DELEGATE_SLASH_SOURCE:
            line = _text_line(self._head(event, LanguageStream.DELEGATE), payload["text"])
        else:
            self._user_window.add(payload["text"])
            line = _text_line(
                self._head(event, LanguageStream.USER), payload["text"], self._user_window
            )
        return {**line, "turn": payload["turn_index"], "slash_source": source}

    def _reply_line(self, event: RecordedEvent) -> Line:
        payload = event["payload"]
        self._model_window.add(payload["text"])
        if self._turn is None:
            self._turn = _Turn(payload["turn_index"], "")
        self._turn.replies.append((str(payload["text"]), payload.get("stop_reason")))
        self._relation_head = self._head(event, LanguageStream.RELATION)
        usage = payload.get("usage") or payload.get("model_usage") or {}
        return {
            **_text_line(
                self._head(event, LanguageStream.MODEL), payload["text"], self._model_window
            ),
            "turn": payload["turn_index"],
            "step": payload.get("step"),
            "stop_reason": payload.get("stop_reason"),
            "reply_model": usage.get("model"),
        }

    def _head(self, event: RecordedEvent, stream: LanguageStream) -> Line:
        return {
            **self._keys,
            **{f"setting_{name}": value for name, value in sorted(self._settings.items())},
            "seq": event["seq"],
            "t": event["t"],
            "stream": str(stream),
            "guidance_sha256": self._guidance,
        }


def language_lines(record: Path | Iterable[RecordedEvent]) -> Iterator[Line]:
    events = read_record(record, resolve_blobs=True) if isinstance(record, Path) else record
    reader = _LineReader()
    for event in events:
        yield from reader.read(event)
    yield from reader.relation_lines()


def relation_values(user_text: str, reply_text: str) -> dict[str, float | None]:
    user, reply = parse(user_text), parse(reply_text)
    return {
        "length_ratio": relation.length_ratio(user, reply),
        "lexical_echo": relation.lexical_echo(user, reply),
        **{
            f"phrase_copy_{name}": value for name, value in relation.phrase_copy(user, reply).items()
        },
        "ncd": relation.ncd(user_text, reply_text),
        **relation.lsm(user, reply),
    }


def _text_line(head: Line, text: str, window: _Window | None = None) -> Line:
    own = profile(text)
    values: dict[str, Any] = {"text": own.measures}
    if window is not None:
        values["window"] = window.measures()
    return {**head, **own.provenance(), "values": values, "partials": own.partials}


def line_json(line: Mapping[str, Any]) -> str:
    return json.dumps(
        line, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )
```

2. **`tests/orchestration/language/test_language_lines.py`**. Old:

```python
from topologies.session.language_analysis.lines import Pairing
from topologies.session.language_analysis.lines import Stream
```

New:

```python
from topologies.session.session_vocabulary.kinds import LanguagePairing as Pairing
from topologies.session.session_vocabulary.kinds import LanguageStream as Stream
```

3. `uv run --project . ruff format topologies/session/language_analysis/lines.py`, then `uv run --project . python scripts/check_complexity.py --prune`. The entry of `language_lines` goes, and no other.

### Content assertions

- `sh -c '! grep -n "language_analysis/lines.py" scripts/complexity_baseline.json'`
- `sh -c '! git grep -nE "language_analysis\.lines import (Pairing|Stream)" -- "*.py"'`
- `sh -c '! grep -n "noqa" topologies/session/language_analysis/lines.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/language_analysis/lines.py tests/orchestration/language/test_language_lines.py` returns 0
- `uv run --project . ruff format --check topologies/session/language_analysis/lines.py tests/orchestration/language/test_language_lines.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/language_analysis/lines.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/lines.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/language/test_numbers_are_pinned.py tests/orchestration/language tests/orchestration/command_line/test_language_verb.py tests/test_language_route_168.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_a_record_gives_the_lines_it_gave` reads fifteen lines whole: a reply before any message, two replies in a turn, a change of a setting, a delegate's message, and a message nobody answers.

## rules

- 13: the kinds of event are a table of what takes each.
- 14: what changes the reader's state gives no line but for its own, and each kind has one method.
- 15: the six variables and two inner functions are one class.
- 16: the names of a stream and a pairing have one home.

## done criteria

The lines of the pinned events are those of card 555.

## notes

The events of a record are read as dicts: a record may hold kinds and fields of an older version, and the reader asks each for what it needs, as today.

`turn_pairings` takes a turn's replies as pairs of text and stop reason, which is what `_Turn` keeps.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module, its test's two imports and its baseline, one concept.

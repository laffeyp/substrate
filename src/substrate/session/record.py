# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The session turn as one definition: `Turn`, `SessionRecord` and the reply rule.

Three readers used to decide what a turn's reply is by folding a session's event dicts, and two of
them re-encoded the same rule: `turn_replies` (`vocabulary.py`) and `slice_kind_matches`
(`context_slice.py`) both carried "a `ModelReply` whose `stop_reason` is not `tool_use`, or an
old-record `FinalAnswer`". This module gives that rule one home — `is_final_reply` — and gives the
turn one type — `Turn` — reconstructed from a record's events by `SessionRecord.turns()`.

`turn_replies` derives each turn's `(final_reply_seq, final_reply_text)` from `.turns()`;
`slice_kind_matches` reads `is_final_reply`; `turn_pairings` reads a `Turn`'s replies. The reply rule
appears once, here.

Build-time types, not record vocabulary (K266): `Turn` names nothing on the wire — no Producer emits
it and no record carries it — so it stays out of `SESSION_KINDS` and out of the `session/__init__.py`
namespace the vocabulary test enumerates, the same treatment `turn.py`'s `Phase` / `TurnState` take.
`SessionRecord` is the kernel `Record` with `.turns()`: it shares the record's cached frames and
blob resolver, and is built from a `Record`, a path or envelope dicts by `SessionRecord.of`.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any, cast

from msgspec import Struct

from ..kernel.log.read_model import Record
from ..kernel.log.record_reader import resolve_blob_payload
from substrate.agents.tool_loop.events import FinalAnswer
from .structs import ModelReply, ModelThinking, UserMessage
from .vocabulary import (
    LanguagePairing as Pairing,
    StopReason,
)


def is_final_reply(kind: str | None, payload: Mapping[str, Any]) -> bool:
    """The turn-reply rule, in one place (session vocabulary § K.1, § K.3).

    A turn's reply is a `ModelReply` whose `stop_reason` is not `tool_use` — a reply that ends the
    turn, not one that calls a tool — or, on a record written before vocabulary v0.3, a `FinalAnswer`
    (its `ModelReply` carried no `stop_reason` and so is not counted, so a reply is never counted
    twice). `payload` is the envelope's payload; the caller passes a `Mapping`.
    """
    return kind == FinalAnswer.__name__ or (
        kind == ModelReply.__name__
        and "stop_reason" in payload
        and payload["stop_reason"] != StopReason.TOOL_USE
    )


class Turn(Struct, frozen=True):
    """One turn of a session, reconstructed from its events (build-time only — never emitted).

    `index` is the turn's `turn_index`; `user_text` is the text of the `UserMessage` that opened it;
    `replies` is the turn's `ModelReply` events in record order as `(seq, text, stop_reason)` — every
    model step's reply, the tool-calling ones included; `thinking` is the `ModelThinking` chunks the
    turn's model steps wrote, in record order (§ AI — a thinking kind rides a turn and
    starts no producer, so it folds into the `Turn` and no reply reader depends on it). `final_reply_seq`
    / `final_reply_text` name the reply `is_final_reply` matched — the turn's answer — or `None` / ""
    when the turn produced none. Not a record vocabulary Struct: never emitted or serialized, so it
    declares no kind name and joins no `SESSION_KINDS` list (K266).
    """

    index: int
    user_text: str = ""
    replies: tuple[tuple[int, str, str | None], ...] = ()
    thinking: tuple[str, ...] = ()
    final_reply_seq: int | None = None
    final_reply_text: str = ""

    @property
    def pairings(self) -> list[tuple[Pairing, str]]:
        """This turn's `(FINAL, …)` / `(TURN, …)` relation texts (§ W.1), from its replies."""
        return turn_pairings([(text, stop) for _seq, text, stop in self.replies])


class _TurnBuilder:
    """Mutable accumulator for one turn during the fold; frozen into a `Turn` by `build`."""

    __slots__ = ("index", "user_text", "replies", "thinking", "final")

    def __init__(self, index: int, user_text: str) -> None:
        self.index = index
        self.user_text = user_text
        self.replies: list[tuple[int, str, str | None]] = []
        self.thinking: list[str] = []
        self.final: tuple[int, str] | None = None

    def build(self) -> Turn:
        return Turn(
            index=self.index,
            user_text=self.user_text,
            replies=tuple(self.replies),
            thinking=tuple(self.thinking),
            final_reply_seq=None if self.final is None else self.final[0],
            final_reply_text="" if self.final is None else self.final[1],
        )


class SessionRecord(Record):
    """A session record: the kernel `Record` with `.turns()`, the one turn definition.

    Shares `Record`'s cached frames and blob resolver. Built by `SessionRecord.of` from a `Record`
    (its frames reused), a path (opened once; a blob-stub payload is redeemed when `turns()` reads
    it), or envelope dicts already in hand (no blob store, so a stub stays a stub, as it was when
    this class held the iterable itself).
    """

    @classmethod
    def of(cls, source: Record | Path | str | Iterable[Mapping[str, Any]]) -> SessionRecord:
        if isinstance(source, Record) and not isinstance(source, cls):
            return cls(source.root, source._frames)
        # `Record.of` builds `cls(...)` for a path or an iterable, so this is a SessionRecord.
        return cast(
            "SessionRecord",
            super().of(cast("Record | Path | str | Iterable[dict[str, Any]]", source)),
        )

    def _envelopes(self) -> Iterator[Mapping[str, Any]]:
        """The record's frames as envelope dicts, a stub payload redeemed when the record has a
        blob store (`root`); with none, the frames exactly as given."""
        for env in self.events_raw():
            if self.root is None:
                yield env
            else:
                yield {**env, "payload": resolve_blob_payload(env.get("payload"), self.root)}

    def turns(self) -> list[Turn]:
        """The record's turns, in record order.

        A `UserMessage` opens a turn; each `ModelReply` joins the open turn's `replies` and, when
        `is_final_reply` matches it, becomes the turn's final reply; a `FinalAnswer` (old records)
        becomes the final reply; a `ModelThinking` chunk folds into the open turn's `thinking`. A
        reply or thinking that arrives before any `UserMessage` opens an implicit turn, so a reply is
        never dropped (`turn_replies` counts every matching envelope, turn-boundary or not).
        """
        builders: list[_TurnBuilder] = []
        cur: _TurnBuilder | None = None

        def _open_implicit() -> _TurnBuilder:
            b = _TurnBuilder(index=len(builders), user_text="")
            builders.append(b)
            return b

        for env in self._envelopes():
            kind = env.get("kind")
            payload_raw = env.get("payload") or {}
            payload: Mapping[str, Any] = payload_raw if isinstance(payload_raw, Mapping) else {}
            if kind == UserMessage.__name__:
                cur = _TurnBuilder(
                    index=int(payload.get("turn_index", len(builders))),
                    user_text=str(payload.get("text", "")),
                )
                builders.append(cur)
            elif kind == ModelReply.__name__:
                if cur is None:
                    cur = _open_implicit()
                seq = int(env.get("seq", -1))
                text = str(payload.get("text", ""))
                cur.replies.append((seq, text, payload.get("stop_reason")))
                if is_final_reply(kind, payload):
                    cur.final = (seq, text)
            elif kind == FinalAnswer.__name__:
                if cur is None:
                    cur = _open_implicit()
                if is_final_reply(kind, payload):
                    cur.final = (int(env.get("seq", -1)), str(payload.get("text", "")))
            elif kind == ModelThinking.__name__:
                if cur is None:
                    cur = _open_implicit()
                cur.thinking.append(str(payload.get("chunk", "")))

        return [b.build() for b in builders]


def turn_pairings(replies: Sequence[tuple[str, str | None]]) -> list[tuple[Pairing, str]]:
    """The two reply texts a turn's relation is measured against (§ W.1), from the turn's replies as
    `(text, stop reason)`: the final reply, and all the replies joined in order. The final reply is
    the last whose stop reason is `end_turn` or `wrap_up`; replies recorded before `ModelReply`
    carried a stop reason have none, and then the last reply is final.
    """
    finals = [text for text, stop in replies if stop in (StopReason.END_TURN, StopReason.WRAP_UP)]
    return [
        (Pairing.FINAL, (finals or [text for text, _ in replies])[-1]),
        (Pairing.TURN, "\n\n".join(text for text, _ in replies)),
    ]


__all__ = ["SessionRecord", "Turn", "is_final_reply", "turn_pairings"]

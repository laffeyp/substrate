# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Language lines: every text of a session record, measured ().

A read-only projection. It reads a record, adds nothing to it, and yields one dict per measured
text: each user message, each model reply, each turn's relation (twice: with the final reply, and
with all the turn's replies), and each composed prompt. `line_json` writes a line as canonical JSON,
so the same record always gives the same bytes.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path
from typing import Any

from substrate.kernel.log.record_reader import read_record
from ..kernel.kinds import RUN_STARTED
from ..language import parse, profile, words
from ..language import relation as rel
from ..language.measures import MIN_WORDS_ENTROPY, MIN_WORDS_LSM
from .record import turn_pairings
from .vocabulary import LanguagePairing as Pairing  # noqa: F401  # re-exported: a reader names it here
from .vocabulary import (
    DELEGATE_SLASH_SOURCE,
    LanguageStream as Stream,
    SESSION_CHANGE_FIELDS,
)
from .structs import ModelReply, PromptComposed, SessionChanged, SessionStarted, UserMessage

# The trailing window: back to the largest one-text minimum ("Windows").
WINDOW_WORDS = MIN_WORDS_ENTROPY


class _Window:
    """One stream's latest texts, back to WINDOW_WORDS words."""

    def __init__(self) -> None:
        self.texts: list[tuple[str, int]] = []

    def add(self, text: str) -> None:
        self.texts.append((text, len(words(parse(text)))))
        total = 0
        for i in range(len(self.texts) - 1, -1, -1):
            total += self.texts[i][1]
            if total >= WINDOW_WORDS:
                self.texts = self.texts[i:]
                return

    def joined(self) -> str:
        return "\n\n".join(t for t, _ in self.texts)

    def size(self) -> dict[str, int]:
        return {"window_words": sum(n for _, n in self.texts), "window_texts": len(self.texts)}


def language_lines(record: Path | Iterable[Mapping[str, Any]]) -> Iterator[dict[str, Any]]:
    """One measured line per text of a session record, in record order."""
    events: Iterable[Mapping[str, Any]] = (
        read_record(record, resolve_blobs=True) if isinstance(record, Path) else record
    )
    keys: dict[str, Any] = {}
    settings: dict[str, Any] = {}
    guidance: str | None = None
    windows = {Stream.USER: _Window(), Stream.MODEL: _Window()}
    # The turn a reply belongs to is the latest UserMessage before it, by record order: the
    # session topology pairs them so, and the turn_index fields of records written before the
    # registry counted live messages can disagree between a message and its replies.
    current: dict[str, Any] | None = None

    def base(e: Mapping[str, Any], stream: Stream) -> dict[str, Any]:
        return {
            **keys,
            **{f"setting_{k}": v for k, v in sorted(settings.items())},
            "seq": e["seq"],
            "t": e["t"],
            "stream": str(stream),
            "guidance_sha256": guidance,
        }

    def relation_lines(turn: dict[str, Any]) -> Iterator[dict[str, Any]]:
        if not turn["replies"]:
            return
        window_lsm = rel.lsm(
            parse(windows[Stream.USER].joined()),
            parse(windows[Stream.MODEL].joined()),
            MIN_WORDS_LSM,
        )
        for pairing, reply_text in turn_pairings(
            [(str(r["text"]), r.get("stop_reason")) for r in turn["replies"]]
        ):
            values: dict[str, Any] = {
                **relation_values(turn["text"], reply_text),
                **{f"window_{k}": v for k, v in window_lsm.items()},
            }
            yield {
                **turn["base"],
                **profile("").provenance(),
                "turn": turn["turn"],
                "pairing": str(pairing),
                "values": values,
            }

    pending: dict[str, Any] | None = None  # the turn whose relation lines are due
    for e in events:
        kind, p = e["kind"], e["payload"]
        if pending is not None and kind == UserMessage.__name__:
            yield from relation_lines(pending)
            pending = None
        if kind == RUN_STARTED:
            keys["topology"] = p.get("name")
        elif kind == SessionStarted.__name__:
            keys.update(
                session_id=p["session_id"],
                driver_model=p["driver_model"],
                model_class=p.get("model_class", ""),
                workspace_shape=p["workspace_shape"],
            )
            settings.update({f: p[f] for f in SESSION_CHANGE_FIELDS if f in p})
            settings["driver"] = p["driver_model"]
        elif kind == SessionChanged.__name__ and p["field"] in SESSION_CHANGE_FIELDS:
            settings[p["field"]] = p["new"]
        elif kind == PromptComposed.__name__:
            system = p.get("system", "")
            guidance = hashlib.sha256(system.encode("utf-8")).hexdigest()
            text_profile, system_profile = profile(p["text"]), profile(system)
            yield {
                **base(e, Stream.COMPOSED),
                **text_profile.provenance(),
                "values": {"text": text_profile.measures, "system": system_profile.measures},
            }
        elif kind == UserMessage.__name__:
            delegate = p.get("slash_source") == DELEGATE_SLASH_SOURCE
            stream = Stream.DELEGATE if delegate else Stream.USER
            if not delegate:
                windows[Stream.USER].add(p["text"])
            current = {"turn": p["turn_index"], "text": p["text"], "replies": []}
            yield _text_line(
                e, base(e, stream), p["text"], windows[Stream.USER] if not delegate else None
            ) | {
                "turn": p["turn_index"],
                "slash_source": p.get("slash_source"),
            }
        elif kind == ModelReply.__name__:
            windows[Stream.MODEL].add(p["text"])
            if current is None:
                current = {"turn": p["turn_index"], "text": "", "replies": []}
            turn = current
            turn["replies"].append(p)
            # The relation lines carry the keys as they stand at the turn's last reply.
            turn["base"] = base(e, Stream.RELATION)
            pending = turn
            yield _text_line(e, base(e, Stream.MODEL), p["text"], windows[Stream.MODEL]) | {
                "turn": p["turn_index"],
                "step": p.get("step"),
                "stop_reason": p.get("stop_reason"),
                # `usage` since ModelReply gained it; `model_usage` in older records.
                "reply_model": (p.get("usage") or p.get("model_usage") or {}).get("model"),
            }
    if pending is not None:
        yield from relation_lines(pending)


def relation_values(user_text: str, reply_text: str) -> dict[str, Any]:
    """The relation measures of one user text and one reply text ()."""
    user, reply = parse(user_text), parse(reply_text)
    return {
        "length_ratio": rel.length_ratio(user, reply),
        "lexical_echo": rel.lexical_echo(user, reply),
        **{f"phrase_copy_{k}": v for k, v in rel.phrase_copy(user, reply).items()},
        "ncd": rel.ncd(user_text, reply_text),
        **rel.lsm(user, reply),
    }


def _text_line(
    e: Mapping[str, Any], head: dict[str, Any], text: str, window: _Window | None
) -> dict[str, Any]:
    own = profile(text)
    values: dict[str, Any] = {"text": own.measures}
    if window is not None:
        values["window"] = {**profile(window.joined()).measures, **window.size()}
    return {**head, **own.provenance(), "values": values, "partials": own.partials}


def line_json(line: Mapping[str, Any]) -> str:
    """One line as canonical JSON: sorted keys, no NaN, UTF-8 as written."""
    return json.dumps(
        line, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )

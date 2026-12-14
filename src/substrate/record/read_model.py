# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`Record`, the read model over a run's log (stage 10, design r4 "Reading the record").

The log is the write model. `Record.open(path)` reads and CRC-checks the frames ONCE and keeps
them, so several questions about one record cost one read (today every `projections/` function
calls `load_envelopes` first, so a provenance question and a graph question read the file twice).
It owns four things: the cached frames, the index of firings, the run's `TopologyManifest`, and
the blob resolver.

Two views of the same cached frames:

- `events()` yields one `types.Event` per frame, in seq order. A lifecycle frame's payload is the
  typed Struct from `lifecycle.py` (`TriggerFired`, `ProducerStarted`, ...); an application frame's
  payload stays the decoded JSON value. A blob-stub payload is redeemed by default, lazily, as the
  iterator reaches the frame.
- `events_raw()` yields the frame dicts exactly as written (blob stubs left in place), for the
  integrity readers (torn-tail, blob-integrity, byte comparison). The dicts are the cache itself,
  so a caller must not mutate them.

`read_record` and `load_envelopes` are unchanged and keep their `resolve_blobs` flag for external
callers; `Record` is the read surface the projections move onto, one at a time.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import msgspec
from msgspec import UNSET, Struct

from .._support.limits import INITIAL_TRIGGER_ID
from .._support.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TRIGGER_FIRED,
)
from .._support.errors import ProducerNotFound, RecordIncompleteError, UnsupportedFrameVersion
from ..runtime.lifecycle_events import LIFECYCLE_STRUCT_BY_KIND, ProducerStarted, TriggerFired
from ..runtime.lifecycle_events import TopologyManifest
from ..event import Event, ProducerRef
from .record_reader import _read_record_raw, resolve_blob_payload


class Explanation(Struct, frozen=True):
    kind: str
    instance: str
    parent: str | None
    cause: str
    trigger_id: str | None
    firing_key: str | None
    input_sha256: str | None
    at_seq: int


@dataclass(frozen=True)
class RunSpan:
    run_id: str | None
    previous_run_id: str | None
    frames: tuple[dict[str, Any], ...]
    finalised: bool

    @property
    def first_seq(self) -> int:
        return int(self.frames[0]["seq"])

    @property
    def last_seq(self) -> int:
        return int(self.frames[-1]["seq"])


def _span(frames: list[dict[str, Any]]) -> RunSpan:
    opening = frames[0]["payload"] if frames[0].get("kind") == RUN_STARTED else None
    opening = opening if isinstance(opening, dict) else {}
    run_id = opening.get("run_id")
    previous = opening.get("previous_run_id")
    return RunSpan(
        run_id=run_id if isinstance(run_id, str) else None,
        previous_run_id=previous if isinstance(previous, str) else None,
        frames=tuple(frames),
        finalised=any(frame.get("kind") == RUN_FINALISED for frame in frames),
    )


def _instance_of(producer: str) -> str:
    if producer.endswith("]") and "[" in producer:
        return producer[producer.index("[") + 1 : -1]
    return producer


def _frame_version(schema: str) -> int | None:
    _, sep, tail = schema.rpartition("@")
    return int(tail) if sep and tail.isdecimal() else None


def _typed(kind: str, schema: str, payload: Any) -> Any:
    struct = LIFECYCLE_STRUCT_BY_KIND.get(kind)
    if struct is None:
        return payload
    version = _frame_version(schema)
    if version is not None and version > LIFECYCLE_SCHEMA_VERSION:
        raise UnsupportedFrameVersion(kind, version, LIFECYCLE_SCHEMA_VERSION)
    return msgspec.convert(payload, struct)


class Record:
    def __init__(self, root: Path | None, frames: list[dict[str, Any]]) -> None:
        self.root = root
        self._frames = frames
        self._firings: dict[str, tuple[TriggerFired, int]] | None = None
        self._starts: dict[str, ProducerRef] | None = None
        self._manifest: TopologyManifest | None = None

    @classmethod
    def open(cls, path: Path | str) -> Record:
        root = Path(path)
        return cls(root, list(_read_record_raw(root)))

    @classmethod
    def of(cls, source: Record | Path | str | Iterable[dict[str, Any]]) -> Record:
        if isinstance(source, Record):
            return source
        if isinstance(source, (str, Path)):
            return cls.open(source)
        return cls(None, list(source))

    def events_raw(self) -> Iterator[dict[str, Any]]:
        return iter(self._frames)

    def events(self, *, resolve_blobs: bool = True) -> Iterator[Event]:
        for env in self._frames:
            event = Event.from_envelope(env)
            payload = event.payload
            if resolve_blobs and self.root is not None:
                payload = resolve_blob_payload(payload, self.root)
            yield Event(
                seq=event.seq,
                kind=event.kind,
                schema=event.schema,
                producer=event.producer,
                t=event.t,
                payload=_typed(event.kind, event.schema, payload),
            )

    def _index(self) -> tuple[dict[str, tuple[TriggerFired, int]], dict[str, ProducerRef]]:
        if self._firings is None or self._starts is None:
            firings: dict[str, tuple[TriggerFired, int]] = {}
            starts: dict[str, ProducerRef] = {}
            for env in self._frames:
                kind = env.get("kind")
                if kind == TRIGGER_FIRED:
                    fired = msgspec.convert(env["payload"], TriggerFired)
                    firings[fired.instance] = (fired, int(env["seq"]))
                elif kind == PRODUCER_STARTED:
                    started = msgspec.convert(env["payload"], ProducerStarted)
                    starts[started.producer.instance] = started.producer
            self._firings, self._starts = firings, starts
        return self._firings, self._starts

    def runs(self) -> tuple[RunSpan, ...]:
        spans: list[RunSpan] = []
        current: list[dict[str, Any]] = []
        for frame in self._frames:
            if frame.get("kind") == RUN_STARTED and current:
                spans.append(_span(current))
                current = []
            current.append(frame)
        if current:
            spans.append(_span(current))
        return tuple(spans)

    def topology(self) -> TopologyManifest:
        if self._manifest is None:
            frame = next((f for f in reversed(self._frames) if f.get("kind") == RUN_STARTED), None)
            if frame is not None:
                latest = next(Record(self.root, [frame]).events())
                manifest: TopologyManifest = latest.payload.topology
                if manifest.initial_producers is UNSET:
                    manifest = msgspec.structs.replace(
                        manifest, initial_producers=self._initial_firings()
                    )
                self._manifest = manifest
            else:
                raise RecordIncompleteError(
                    "no substrate.RunStarted manifest in record; cannot project a topology"
                )
        return self._manifest

    def _initial_firings(self) -> list[str]:
        return [
            str(env["payload"]["factory"])
            for env in self._frames
            if env.get("kind") == TRIGGER_FIRED
            and env["payload"].get("trigger_id") == INITIAL_TRIGGER_ID
            and isinstance(env["payload"].get("factory"), str)
        ]

    def explain(self, instance: str) -> Explanation:
        firings, starts = self._index()
        instance = _instance_of(instance)
        found = firings.get(instance)
        if found is None:
            raise ProducerNotFound(
                f"no substrate.TriggerFired with instance={instance!r} in the record "
                f"(provenance closure broken, or the id is wrong)"
            )
        fired, seq = found
        ref = starts.get(instance)
        return Explanation(
            kind=str(fired.factory or (ref.kind if ref else "") or "<unknown>"),
            instance=instance,
            parent=ref.parent if ref else None,
            cause="RunStarted" if fired.trigger_id == INITIAL_TRIGGER_ID else "TriggerFired",
            trigger_id=fired.trigger_id,
            firing_key=fired.firing_key,
            input_sha256=fired.input_sha256,
            at_seq=seq,
        )

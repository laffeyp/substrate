# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""An application event from outside the run: injected, given on resume, or appended at rest."""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import msgspec
from ulid import ULID

from ..encoding import SafeCanonical, try_canonical
from ..event import Event
from ..event.kinds import (
    RESERVED_PREFIX,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    VOCAB_VERSION,
    is_reserved,
    lifecycle_schema,
)
from ..event.lifecycle import RunStarted, TerminationMatched
from ..exceptions import RegistrationError
from ..record import locking
from ..record.record_reader import hot_segment, recover_and_read, resolve_blob_payload
from ..record.record_writer import RecordWriter
from ..termination.policy import Decision
from .exceptions import RecordNotAtRestError as RecordNotAtRestError
from .payload_resolution import BLOB_THRESHOLD_BYTES, ResolvedEvent, resolve_lifecycle


_ENTRY_LABEL = {
    "resume": "resume_event",
    "inject": "inject_event event",
    "at_rest": "append_at_rest event",
}


# NOTE: This is also an odd confusion of the concept... Producers produce events... there is no need
# to make up an external event class outside of the core Topology. It should be a standard producer
# kind.
@dataclass(frozen=True)
class ExternalEvent:
    event: Any
    entry: Literal["resume", "inject", "at_rest"]

    @property
    def kind(self) -> str:
        return type(self.event).__name__

    def refuse_reserved(self) -> None:
        if is_reserved(self.kind):
            raise RegistrationError(
                f"{_ENTRY_LABEL[self.entry]} kind {self.kind!r} uses the reserved "
                f"{RESERVED_PREFIX!r} namespace; an external event must be an APPLICATION event, "
                f"never a lifecycle frame."
            )

    def canonicalise(self) -> SafeCanonical:
        canonical = try_canonical(self.event)
        if not canonical.ok:
            where = f" at {canonical.at_path}" if canonical.at_path else ""
            raise RegistrationError(
                f"{_ENTRY_LABEL[self.entry]} is not canonical: {canonical.reason}{where}"
            )
        return canonical

    def validate(self) -> SafeCanonical:
        self.refuse_reserved()
        return self.canonicalise()


def _is_pause(event: Event) -> bool:
    return (
        event.kind == TERMINATION_MATCHED
        and event.payload.get("decision") == Decision.PAUSE_AWAIT_INPUT.value
    )


def _refuse_unless_at_rest(recorded: list[Event], root: Path) -> None:
    if not recorded:
        raise RecordNotAtRestError(f"the record at {root} has no frames")
    last = recorded[-1]
    if last.kind != RUN_FINALISED and not _is_pause(last):
        raise RecordNotAtRestError(f"the record at {root} ends with {last.kind!r}, not a pause")


def _latest_run_started(recorded: list[Event], root: Path) -> RunStarted:
    latest = next(event for event in reversed(recorded) if event.kind == RUN_STARTED)
    return msgspec.convert(resolve_blob_payload(latest.payload, root), RunStarted)


def _open_next_run(recorded: list[Event], root: Path) -> list[ResolvedEvent]:
    if recorded[-1].kind != RUN_FINALISED:
        return []
    previous = _latest_run_started(recorded, root)
    opening = msgspec.structs.replace(
        previous,
        run_id=str(ULID()),
        previous_run_id=previous.run_id,
        config={**previous.config, "vocab_version": VOCAB_VERSION},
    )
    return [resolve_lifecycle(opening)]


def _restate_pause(recorded: list[Event], root: Path) -> ResolvedEvent:
    pause = next((event for event in reversed(recorded) if _is_pause(event)), None)
    if pause is None:
        policy = _latest_run_started(recorded, root).topology.policies[0]
        return resolve_lifecycle(
            TerminationMatched(policy=policy, decision=Decision.PAUSE_AWAIT_INPUT.value)
        )
    return ResolvedEvent(
        kind=pause.kind,
        schema=pause.schema,
        producer=None,
        recorded_payload=pause.payload,
        live_payload=pause.payload,
    )


def append_at_rest(record_root: str | Path, event: object) -> int:
    external = ExternalEvent(event, "at_rest")
    canonical = external.validate()
    root = Path(record_root)
    if not root.exists() or hot_segment(root) is None:
        raise RecordNotAtRestError(f"no record at {root}")
    lock_fd = locking.acquire_lock(root, start_time=time.time())
    try:
        recorded = [msgspec.convert(frame, Event) for frame in recover_and_read(root)]
        _refuse_unless_at_rest(recorded, root)
        opening = _open_next_run(recorded, root)
        pause = _restate_pause(recorded, root)
        first_seq = recorded[-1].seq + 1
        record = RecordWriter(root, resume=True)
        try:
            if canonical.nbytes <= BLOB_THRESHOLD_BYTES:
                recorded_payload: Any = canonical.builtins
            else:
                blob_reference = record.put_blob(canonical.raw_bytes)
                recorded_payload = {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}
            added = ResolvedEvent(
                kind=external.kind,
                schema=lifecycle_schema(external.kind),
                producer=None,
                recorded_payload=recorded_payload,
                live_payload=canonical.builtins,
            )
            for seq, resolved in enumerate([*opening, added, pause], start=first_seq):
                record.append(resolved.recorded_event(seq, time.time()))
        finally:
            record.close()
    finally:
        locking.release_lock(lock_fd)
    return first_seq + len(opening)

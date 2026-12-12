# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""An application event appended to a record whose run is paused."""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from .constants import BLOB_THRESHOLD_BYTES
from .envelope import build_envelope
from .kinds import LIFECYCLE_SCHEMA_VERSION, TERMINATION_MATCHED, is_reserved
from .encoding import SafeCanonical, try_canonical
from .log import locking
from .log.record_reader import hot_segment, recover_and_read
from .log.record_writer import RecordWriter
from .termination import Decision
from .registration import RegistrationError


_ENTRY_LABEL = {
    "resume": "resume_event",
    "inject": "inject_event event",
    "at_rest": "append_at_rest event",
}


@dataclass(frozen=True)
class ExternalEvent:
    """An application event arriving from outside the topology, and the one check it must pass.

    `entry` names the door it came through: `Runtime.resume` ("resume"), `Runtime.inject_event`
    ("inject") or `append_at_rest` ("at_rest"). All three refuse a reserved `substrate.*` kind (it
    would forge a lifecycle frame) and a payload outside the canonical whitelist, with
    `RegistrationError`; the entry only picks the words of the message. The frame on disk is the
    same whichever door the event used: `producer` null, schema `<kind>@<lifecycle version>`.
    """

    event: Any
    entry: Literal["resume", "inject", "at_rest"]

    @property
    def kind(self) -> str:
        return type(self.event).__name__

    def refuse_reserved(self) -> None:
        """Raise `RegistrationError` if the event's kind is in the reserved `substrate.` namespace."""
        if is_reserved(self.kind):
            raise RegistrationError(
                f"{_ENTRY_LABEL[self.entry]} kind {self.kind!r} uses the reserved 'substrate.' "
                f"namespace; an external event must be an APPLICATION event, never a lifecycle "
                f"frame."
            )

    def canonicalise(self) -> SafeCanonical:
        """The event's canonical form (builtins, bytes, size); `RegistrationError` if it has none."""
        canonical = try_canonical(self.event)
        if not canonical.ok:
            where = f" at {canonical.at_path}" if canonical.at_path else ""
            raise RegistrationError(
                f"{_ENTRY_LABEL[self.entry]} is not canonical: {canonical.reason}{where}"
            )
        return canonical

    def validate(self) -> SafeCanonical:
        """Both refusals, reserved kind first; the canonical form of an event that passes."""
        self.refuse_reserved()
        return self.canonicalise()


class RecordNotAtRestError(RuntimeError):
    """`append_at_rest` found no record, or a record whose last frame is not a pause
    (`substrate.TerminationMatched`, decision `pause-await-input`). A run is live there, its writer
    died mid-run, or it finalised; `substrate.RunFinalised` is terminal and no event follows it
    (vocabulary RUN-BOUNDARY), so none of them takes an at-rest append."""


def append_at_rest(record_root: str | Path, event: Any) -> int:
    """Append an APPLICATION event to a record whose run is paused, without resuming it. Returns
    the event's seq. Vocabulary v0.4, AT-REST APPEND.

    Peer to `Runtime.inject_event`, which appends to a LIVE run's record; a session between turns
    has no live run, and `Runtime.resume` would start one, since the event it appends is the one the
    resume Trigger subscribes to. This call starts nothing: no topology is built, no Trigger is
    evaluated, no Producer runs.

    Under the record's exclusive lock (so it cannot interleave with a run, and a live run makes it
    raise `BusLockedError`), it recovers a torn tail, reads the record, and appends two frames: the
    event, with `producer` null like every external event, and then a copy of the record's last
    frame, the pause, with the same payload, so the record still ends paused. Every reader that
    takes the last frame as the run's state (the registry's status scan, the graph projection's
    pause) reads the same state after the append as before it. A finalised record is refused: its
    `substrate.RunFinalised` is terminal. Seq continues the record's sequence; a
    payload over the blob threshold goes to the blob store, as an injected event's does.

    Same refusals as `inject_event`: a reserved `substrate.*` kind or a non-canonical payload
    raises `RegistrationError`, before the lock is taken. A record with no frames, or one not at
    rest, raises `RecordNotAtRestError` and is left unchanged.
    """
    external = ExternalEvent(event, "at_rest")
    sc = external.validate()
    kind = external.kind
    root = Path(record_root)
    if not root.exists() or hot_segment(root) is None:
        raise RecordNotAtRestError(f"no record at {root}")
    lock_fd = locking.acquire_lock(root, start_time=time.time())
    try:
        envelopes = recover_and_read(root, resolve_blobs=False)
        if not envelopes:
            raise RecordNotAtRestError(f"the record at {root} has no frames")
        last = envelopes[-1]
        last_kind = str(last.get("kind", ""))
        last_payload = last.get("payload")
        at_rest = (
            last_kind == TERMINATION_MATCHED
            and isinstance(last_payload, dict)
            and last_payload.get("decision") == Decision.PAUSE_AWAIT_INPUT.value
        )
        if not at_rest:
            raise RecordNotAtRestError(f"the record at {root} ends with {last_kind!r}, not a pause")
        seq = int(last["seq"]) + 1
        record = RecordWriter(root, resume=True)
        try:
            if sc.nbytes <= BLOB_THRESHOLD_BYTES:
                disk_payload: Any = sc.builtins
            else:
                blob_reference = record.put_blob(sc.raw_bytes)
                disk_payload = {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}
            # Outside any run, so no Bus and no next_seq — but the frame shape is the one every
            # append builds (the shared envelope constructor). Seq is taken from the record's tail.
            record.append(
                build_envelope(
                    seq, kind, f"{kind}@{LIFECYCLE_SCHEMA_VERSION}", None, time.time(), disk_payload
                )
            )
            record.append(
                build_envelope(
                    seq + 1,
                    last_kind,
                    last.get("schema", f"{last_kind}@{LIFECYCLE_SCHEMA_VERSION}"),
                    None,
                    time.time(),
                    last_payload,
                )
            )
        finally:
            record.close()
    finally:
        locking.release_lock(lock_fd)
    return seq

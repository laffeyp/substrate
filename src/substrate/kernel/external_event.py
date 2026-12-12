# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""An application event appended to a record at rest."""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from ulid import ULID

from .constants import BLOB_THRESHOLD_BYTES
from .envelope import build_envelope
from .kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    VOCAB_VERSION,
    is_reserved,
)
from .encoding import SafeCanonical, try_canonical
from .log import locking
from .log.record_reader import hot_segment, recover_and_read, resolve_blob_payload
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
        """Raise `RegistrationError` if the event's kind is in the reserved `substrate.`
        namespace."""
        if is_reserved(self.kind):
            raise RegistrationError(
                f"{_ENTRY_LABEL[self.entry]} kind {self.kind!r} uses the reserved 'substrate.' "
                f"namespace; an external event must be an APPLICATION event, never a lifecycle "
                f"frame."
            )

    def canonicalise(self) -> SafeCanonical:
        """The event's canonical form (builtins, bytes, size); `RegistrationError` if it has
        none."""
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
    """`append_at_rest` found no record, or a record whose last frame is neither a pause
    (`substrate.TerminationMatched`, decision `pause-await-input`) nor a `substrate.RunFinalised`.
    A run is live there, or its writer died mid-run."""


def _is_pause(envelope: dict[str, Any]) -> bool:
    payload = envelope.get("payload")
    return (
        envelope.get("kind") == TERMINATION_MATCHED
        and isinstance(payload, dict)
        and payload.get("decision") == Decision.PAUSE_AWAIT_INPUT.value
    )


def _next_run_frames(
    envelopes: list[dict[str, Any]], root: Path
) -> tuple[dict[str, Any], dict[str, Any]]:
    """The RunStarted payload and the pause payload that open and close the next run on a record
    whose last run finalised. The RunStarted is the latest run's, with a new run_id,
    `previous_run_id` naming that run, and the current vocabulary stamp. The pause restates the
    latest pause on the record (policy and resume condition), or names the manifest's
    policy when the record never paused."""
    opening = next(e for e in reversed(envelopes) if e.get("kind") == RUN_STARTED)
    manifest = dict(resolve_blob_payload(opening["payload"], root))
    previous_run_id = manifest["run_id"]
    manifest["run_id"] = str(ULID())
    manifest["previous_run_id"] = previous_run_id
    manifest["config"] = {**manifest["config"], "vocab_version": VOCAB_VERSION}
    paused = next((e["payload"] for e in reversed(envelopes) if _is_pause(e)), None)
    if paused is None:
        paused = {
            "policy": manifest["topology"]["policies"][0],
            "decision": Decision.PAUSE_AWAIT_INPUT.value,
        }
    return manifest, paused


def append_at_rest(record_root: str | Path, event: Any) -> int:
    """Append an APPLICATION event to a record at rest, without resuming it. Returns the event's
    seq. Vocabulary v0.8, AT-REST APPEND.

    Peer to `Runtime.inject_event`, which appends to a LIVE run's record; a session between turns
    has no live run, and `Runtime.resume` would start one, since the event it appends is the one the
    resume Trigger subscribes to. This call starts nothing: no topology is built, no Trigger is
    evaluated, no Producer runs.

    Under the record's exclusive lock (so it cannot interleave with a run, and a live run makes it
    raise `BusLockedError`), it recovers a torn tail, reads the record, and appends the event, with
    `producer` null like every external event, and then the pause, so the record still ends at
    rest. When the last frame is a pause, the pause is a copy of it with the same payload; every
    reader that takes the last frame as the run's state (the registry's status scan, the graph
    projection's pause) reads the same state after the append as before it. When the last frame is
    a `substrate.RunFinalised`, the event starts the next run, as `Runtime.resume` does: a
    `substrate.RunStarted` (the latest run's manifest, a new run_id, `previous_run_id` naming the
    run that finalised) comes first, the event follows, and the pause closes the record at rest.
    Seq continues the record's sequence; a payload over the blob threshold goes to the blob store,
    as an injected event's does.

    Same refusals as `inject_event`: a reserved `substrate.*` kind or a non-canonical payload
    raises `RegistrationError`, before the lock is taken. A record with no frames, or one with a
    run live on it, raises `RecordNotAtRestError` and is left unchanged.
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
        finalised = last_kind == RUN_FINALISED
        if not (finalised or _is_pause(last)):
            raise RecordNotAtRestError(f"the record at {root} ends with {last_kind!r}, not a pause")
        first = int(last["seq"]) + 1
        if finalised:
            manifest, paused = _next_run_frames(envelopes, root)
            opening = [(RUN_STARTED, f"{RUN_STARTED}@{LIFECYCLE_SCHEMA_VERSION}", manifest)]
            closing = (
                TERMINATION_MATCHED,
                f"{TERMINATION_MATCHED}@{LIFECYCLE_SCHEMA_VERSION}",
                paused,
            )
        else:
            opening = []
            closing = (
                last_kind,
                last.get("schema", f"{last_kind}@{LIFECYCLE_SCHEMA_VERSION}"),
                last["payload"],
            )
        record = RecordWriter(root, resume=True)
        try:
            if sc.nbytes <= BLOB_THRESHOLD_BYTES:
                disk_payload: Any = sc.builtins
            else:
                blob_reference = record.put_blob(sc.raw_bytes)
                disk_payload = {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}
            frames = [
                *opening,
                (kind, f"{kind}@{LIFECYCLE_SCHEMA_VERSION}", disk_payload),
                closing,
            ]
            # Outside any run, so no Bus and no next_seq — but the frame shape is the one every
            # append builds (the shared envelope constructor). Seq is taken from the record's tail.
            for offset, (frame_kind, schema, payload) in enumerate(frames):
                record.append(
                    build_envelope(first + offset, frame_kind, schema, None, time.time(), payload)
                )
        finally:
            record.close()
    finally:
        locking.release_lock(lock_fd)
    return first + len(opening)

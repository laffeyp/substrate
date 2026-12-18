# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""An application event from outside the run: injected, given on resume, or appended at rest."""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from ulid import ULID

from ..encoding import SafeCanonical, try_canonical
from ..event import build_envelope
from ..event.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    VOCAB_VERSION,
    is_reserved,
)
from ..exceptions import RegistrationError
from ..record import locking
from ..record.record_reader import hot_segment, recover_and_read, resolve_blob_payload
from ..record.record_writer import RecordWriter
from ..termination.policy import Decision
from .exceptions import RecordNotAtRestError as RecordNotAtRestError
from .payload_resolution import BLOB_THRESHOLD_BYTES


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
                f"{_ENTRY_LABEL[self.entry]} kind {self.kind!r} uses the reserved 'substrate.' "
                f"namespace; an external event must be an APPLICATION event, never a lifecycle "
                f"frame."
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
            for offset, (frame_kind, schema, payload) in enumerate(frames):
                record.append(
                    build_envelope(first + offset, frame_kind, schema, None, time.time(), payload)
                )
        finally:
            record.close()
    finally:
        locking.release_lock(lock_fd)
    return first + len(opening)

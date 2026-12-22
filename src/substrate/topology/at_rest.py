# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Appends an event from outside to a record at rest, as an input Producer writes it in a run."""

from __future__ import annotations

import time
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Any

import msgspec
from ulid import ULID

from ..bus.resolution import Emission, ResolvedEvent, resolve, resolve_lifecycle
from ..event import Event
from ..event.kinds import RUN_FINALISED, RUN_STARTED, TERMINATION_MATCHED, VOCAB_VERSION
from ..event.lifecycle import ProducerCompleted, ProducerStarted, RunStarted, TerminationMatched
from ..record import locking
from ..record.exceptions import RecordNotAtRestError
from ..record.record_reader import hot_segment, recover_and_read, resolve_blob_payload
from ..record.record_writer import RecordWriter
from ..termination.policy import Decision
from .run_start import prepare_outside_start
from .topology import refuse_reserved_input

if TYPE_CHECKING:
    from .topology import Initial


def append_input(record_root: Path | str, initial: Initial[Any]) -> int:
    refuse_reserved_input(initial)
    root = Path(record_root)
    if not root.exists() or hot_segment(root) is None:
        raise RecordNotAtRestError(f"no record at {root}")
    with _locked(root):
        recorded = msgspec.convert(recover_and_read(root), list[Event])
        _refuse_unless_at_rest(recorded, root)
        with closing(RecordWriter(root, resume=True)) as record:
            return _append(record, recorded, initial)


@contextmanager
def _locked(root: Path) -> Iterator[None]:
    lock_fd = locking.acquire_lock(root, start_time=time.time())
    try:
        yield
    finally:
        locking.release_lock(lock_fd)


def _refuse_unless_at_rest(recorded: list[Event], root: Path) -> None:
    if not recorded:
        raise RecordNotAtRestError(f"the record at {root} has no frames")
    last = recorded[-1]
    if last.kind != RUN_FINALISED and not _is_pause(last):
        raise RecordNotAtRestError(
            f"the record at {root} ends with {last.kind!r}, neither a pause nor the end of a run"
        )


def _is_pause(event: Event) -> bool:
    return (
        event.kind == TERMINATION_MATCHED
        and event.payload.get("decision") == Decision.PAUSE_AWAIT_INPUT.value
    )


def _append(record: RecordWriter, recorded: list[Event], initial: Initial[Any]) -> int:
    start = prepare_outside_start(record, initial)
    producer = start.producer
    before = [
        *_opening_of_the_next_run(recorded, record.root),
        resolve_lifecycle(start.fired),
        resolve_lifecycle(ProducerStarted(producer=producer)),
    ]
    event = resolve({producer.kind: initial.producer}, record, Emission(producer, start.input))
    after = [
        resolve_lifecycle(ProducerCompleted(producer=producer)),
        _pause_to_restate(recorded, record.root),
    ]
    first_seq = recorded[-1].seq + 1
    for seq, resolved in enumerate([*before, event, *after], start=first_seq):
        record.append(resolved.recorded_event(seq, time.time()))
    return first_seq + len(before)


def _opening_of_the_next_run(recorded: list[Event], root: Path) -> list[ResolvedEvent]:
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


def _pause_to_restate(recorded: list[Event], root: Path) -> ResolvedEvent:
    pause = next((event for event in reversed(recorded) if _is_pause(event)), None)
    if pause is None:
        policy = _latest_run_started(recorded, root).topology.policies[0]
        return resolve_lifecycle(
            TerminationMatched(policy=policy, decision=Decision.PAUSE_AWAIT_INPUT.value)
        )
    return resolve_lifecycle(msgspec.convert(pause.payload, TerminationMatched))


def _latest_run_started(recorded: list[Event], root: Path) -> RunStarted:
    latest = next(event for event in reversed(recorded) if event.kind == RUN_STARTED)
    return msgspec.convert(resolve_blob_payload(latest.payload, root), RunStarted)

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a Producer starts without a Trigger, and what a resumed run takes back."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from msgspec import MsgspecError

from ..event.lifecycle import INITIAL_TRIGGER_ID, InputBuildFailed
from ..exceptions import InputTypeError, RegistrationError
from ..producer.start import ProducerStart, prepare_start
from ..record.read_model import Record
from ..utils import describe_error

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from .topology import Initial


@dataclass(frozen=True)
class RestoredRun:
    run_id: str | None = None
    name: str | None = None
    is_finalised: bool = False
    counts: Counter[str] = field(default_factory=Counter)


def initial_start(record: RecordWriter, initial: Initial[Any]) -> ProducerStart | InputBuildFailed:
    try:
        return _prepare(record, initial)
    except Exception as exc:  # noqa: BLE001 — an input that cannot be recorded is recorded as such
        return InputBuildFailed(
            trigger_id=INITIAL_TRIGGER_ID, firing_key=INITIAL_TRIGGER_ID, error=describe_error(exc)
        )


def prepare_outside_start(record: RecordWriter, initial: Initial[Any]) -> ProducerStart:
    try:
        return _prepare(record, initial)
    except (InputTypeError, MsgspecError, TypeError) as error:
        raise RegistrationError(
            f'the input of "{initial.producer.kind}" cannot be recorded: {describe_error(error)}'
        ) from error


def _prepare(record: RecordWriter, initial: Initial[Any]) -> ProducerStart:
    return prepare_start(
        record,
        initial.producer.kind,
        initial.input,
        trigger_id=INITIAL_TRIGGER_ID,
        firing_key=INITIAL_TRIGGER_ID,
    )


def restore_run(frames: Iterable[dict[str, Any]]) -> RestoredRun:
    runs = Record.of(frames).runs()
    if not runs:
        return RestoredRun()
    latest = runs[-1]
    name = latest.frames[0]["payload"].get("name") if latest.run_id is not None else None
    return RestoredRun(
        run_id=latest.run_id,
        name=name if isinstance(name, str) else None,
        is_finalised=latest.finalised,
        counts=Counter(str(frame["kind"]) for frame in latest.frames),
    )
